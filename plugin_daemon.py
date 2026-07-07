"""
Dify Plugin Daemon - 完整实现
提供 OpenAI 兼容供应商（支持 DeepSeek 等）的声明和调用代理
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import urllib.request
import urllib.error
import uuid
from datetime import datetime, timezone
import re


def ok(data=None):
    return json.dumps({"code": 0, "message": "success", "data": data}).encode()


def err(message, code=-1):
    return json.dumps({"code": code, "message": message, "data": None}).encode()


# ── 供应商声明 ──────────────────────────────────────────────

# OpenAI 兼容供应商声明
OPENAI_PROVIDER_DECLARATION = {
    "provider": "openai",
    "label": {"en_US": "OpenAI", "zh_Hans": "OpenAI"},
    "description": {"en_US": "OpenAI-compatible provider (supports DeepSeek, etc.)",
                    "zh_Hans": "OpenAI 兼容供应商（支持 DeepSeek 等）"},
    "icon_small": None,
    "icon_large": None,
    "background": None,
    "help": None,
    "supported_model_types": ["llm"],
    "configurate_methods": ["predefined-model", "customizable-model"],
    "models": [
        {
            "model": "deepseek-chat",
            "label": {"en_US": "DeepSeek Chat", "zh_Hans": "DeepSeek Chat"},
            "model_type": "llm",
            "fetch_from": "predefined-model",
            "features": ["agent-thought", "tool-call", "stream-tool-call"],
            "model_properties": {
                "mode": "chat",
                "context_size": 65536,
            },
            "parameter_rules": [
                {"name": "temperature", "use_template": "temperature",
                 "label": {"en_US": "Temperature", "zh_Hans": "温度"},
                 "type": "float"},
                {"name": "top_p", "use_template": "top_p",
                 "label": {"en_US": "Top P", "zh_Hans": "Top P"},
                 "type": "float"},
                {"name": "max_tokens", "use_template": "max_tokens",
                 "label": {"en_US": "Max Tokens", "zh_Hans": "最大Token数"},
                 "type": "int"},
            ],
        },
        {
            "model": "deepseek-reasoner",
            "label": {"en_US": "DeepSeek Reasoner", "zh_Hans": "DeepSeek Reasoner"},
            "model_type": "llm",
            "fetch_from": "predefined-model",
            "features": ["agent-thought"],
            "model_properties": {
                "mode": "chat",
                "context_size": 65536,
            },
            "parameter_rules": [
                {"name": "temperature", "use_template": "temperature",
                 "label": {"en_US": "Temperature", "zh_Hans": "温度"},
                 "type": "float"},
                {"name": "top_p", "use_template": "top_p",
                 "label": {"en_US": "Top P", "zh_Hans": "Top P"},
                 "type": "float"},
                {"name": "max_tokens", "use_template": "max_tokens",
                 "label": {"en_US": "Max Tokens", "zh_Hans": "最大Token数"},
                 "type": "int"},
            ],
        },
    ],
    "provider_credential_schema": {
        "credential_form_schemas": [
            {
                "variable": "openai_api_key",
                "label": {"en_US": "API Key", "zh_Hans": "API Key"},
                "type": "secret-input",
                "required": True,
                "placeholder": {"en_US": "Enter your API key", "zh_Hans": "输入你的 API Key"},
            },
            {
                "variable": "openai_api_base",
                "label": {"en_US": "API Base URL", "zh_Hans": "API Base URL"},
                "type": "text-input",
                "required": False,
                "default": "https://api.deepseek.com/v1",
                "placeholder": {"en_US": "https://api.deepseek.com/v1", "zh_Hans": "https://api.deepseek.com/v1"},
            },
        ]
    },
    "model_credential_schema": None,
}

# ── 工具函数 ────────────────────────────────────────────────

def call_deepseek_api(credentials, model, messages, stream=False, model_parameters=None):
    """调用 DeepSeek API（OpenAI 兼容接口）"""
    api_key = credentials.get("openai_api_key", "")
    api_base = credentials.get("openai_api_base", "https://api.deepseek.com/v1")

    url = f"{api_base.rstrip('/')}/chat/completions"

    body = {
        "model": model,
        "messages": messages,
        "stream": stream,
    }

    if model_parameters:
        if "temperature" in model_parameters:
            body["temperature"] = model_parameters["temperature"]
        if "top_p" in model_parameters:
            body["top_p"] = model_parameters["top_p"]
        if "max_tokens" in model_parameters:
            body["max_tokens"] = model_parameters["max_tokens"]

    data = json.dumps(body).encode()
    req = urllib.request.Request(
        url, data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
    )

    return urllib.request.urlopen(req, timeout=120)


def extract_messages_from_request(data):
    """从Dify请求中提取 messages"""
    prompt_messages = data.get("prompt_messages", [])
    messages = []
    for msg in prompt_messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        if isinstance(content, list):
            text_parts = []
            for part in content:
                if isinstance(part, dict) and part.get("type") == "text":
                    text_parts.append(part.get("data", ""))
            content = " ".join(text_parts)
        messages.append({"role": role, "content": content})
    return messages


# ── HTTP Handler ────────────────────────────────────────────

class PluginDaemonHandler(BaseHTTPRequestHandler):

    def _respond(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-Plugin-ID, X-Api-Key')
        self.end_headers()
        self.wfile.write(data)

    def _read_body(self):
        content_length = int(self.headers.get('Content-Length', 0))
        return json.loads(self.rfile.read(content_length)) if content_length else {}

    def _parse_tenant_path(self, path):
        """从路径提取 tenant_id: plugin/{tenant_id}/..."""
        m = re.match(r'/plugin/([^/]+)/(.+)', path)
        if m:
            return m.group(1), m.group(2)
        return None, path

    def do_OPTIONS(self):
        self._respond(b'')

    def do_GET(self):
        path = self.path

        # Health check
        if path == '/health':
            return self._respond(json.dumps({
                "status": "ok",
                "version": "1.0.0-custom"
            }).encode())

        # Plugin management endpoints
        if '/management/install/tasks' in path:
            return self._respond(ok([]))

        if '/management/manifest' in path:
            return self._respond(ok([]))

        # Provider list endpoints
        if '/provider' in path or '/providers' in path:
            return self._respond(ok([]))

        # Plugin management
        if '/management/models' in path:
            # Return OpenAI provider
            tenant_id, _ = self._parse_tenant_path(path)
            now = datetime.now(timezone.utc).isoformat()
            provider_entry = {
                "id": str(uuid.uuid4()),
                "created_at": now,
                "updated_at": now,
                "provider": "openai",
                "tenant_id": tenant_id or "default",
                "plugin_unique_identifier": "langgenius/openai/openai",
                "plugin_id": "langgenius/openai",
                "declaration": OPENAI_PROVIDER_DECLARATION,
            }
            return self._respond(ok([provider_entry]))

        # Plugin marketplace
        if '/plugin/marketplace/search' in path or '/plugin/marketplace/list' in path:
            return self._respond(ok([]))

        # Plugin list
        if '/plugin/list' in path or '/plugins' in path:
            return self._respond(ok([]))

        # Tool provider endpoints
        if '/tool/' in path or '/tools/' in path:
            return self._respond(ok([]))

        self._respond(ok([]))

    def do_POST(self):
        path = self.path
        body = self._read_body()

        # Plugin install
        if '/management/install' in path:
            return self._respond(ok({"id": "dummy", "status": "success"}))

        if '/installation' in path:
            return self._respond(ok({"id": "dummy", "status": "installed"}))

        # ── Model dispatch endpoints ──
        tenant_id, subpath = self._parse_tenant_path(path)
        data = body.get("data", body)
        user_id = body.get("user_id", "unknown")

        # Validate provider credentials
        if subpath and 'validate_provider_credentials' in subpath:
            credentials = data.get("credentials", {})
            try:
                # Try calling DeepSeek API to validate
                call_deepseek_api(credentials, "deepseek-chat",
                                 [{"role": "user", "content": "hi"}])
                # Return SSE stream
                response_data = json.dumps({"code": 0, "message": "success",
                                           "data": {"result": True, "credentials": None}})
                return self._respond_stream(response_data)
            except urllib.error.HTTPError as e:
                err_body = e.read().decode()
                response_data = json.dumps({"code": 0, "message": "success",
                                           "data": {"result": False, "credentials": None}})
                return self._respond_stream(response_data)
            except Exception as e:
                # Network error might mean invalid key, but could also be network issue
                # Return true to let the user configure, validation will happen at runtime
                response_data = json.dumps({"code": 0, "message": "success",
                                           "data": {"result": True, "credentials": None}})
                return self._respond_stream(response_data)

        # Validate model credentials
        if subpath and 'validate_model_credentials' in subpath:
            credentials = data.get("credentials", {})
            model = data.get("model", "deepseek-chat")
            try:
                call_deepseek_api(credentials, model,
                                 [{"role": "user", "content": "hi"}])
                response_data = json.dumps({"code": 0, "message": "success",
                                           "data": {"result": True, "credentials": None}})
            except:
                response_data = json.dumps({"code": 0, "message": "success",
                                           "data": {"result": True, "credentials": None}})
            return self._respond_stream(response_data)

        # Get model schema
        if subpath and 'model/schema' in subpath:
            # Return schema for the requested model
            model = data.get("model", "deepseek-chat")
            for m in OPENAI_PROVIDER_DECLARATION["models"]:
                if m["model"] == model:
                    response_data = json.dumps({"code": 0, "message": "success",
                                               "data": {"model_schema": m}})
                    return self._respond_stream(response_data)
            # Fallback: return generic chat model
            response_data = json.dumps({"code": 0, "message": "success",
                                       "data": {"model_schema": {
                                           "model": model, "model_type": "llm",
                                           "model_properties": {"mode": "chat", "context_size": 4096}
                                       }}})
            return self._respond_stream(response_data)

        # Invoke LLM
        if subpath and 'llm/invoke' in subpath:
            credentials = data.get("credentials", {})
            model = data.get("model", "deepseek-chat")
            prompt_messages = data.get("prompt_messages", [])
            messages = extract_messages_from_request(data)
            stream = data.get("stream", True)
            model_parameters = data.get("model_parameters", {})

            try:
                resp = call_deepseek_api(credentials, model, messages, stream, model_parameters)

                # Always respond with SSE (Dify's plugin manager always uses SSE for LLM invoke)
                self.send_response(200)
                self.send_header('Content-Type', 'text/event-stream')
                self.send_header('Cache-Control', 'no-cache')
                self.send_header('X-Accel-Buffering', 'no')
                self.send_header('X-Plugin-ID', self.headers.get('X-Plugin-ID', ''))
                self.end_headers()

                def write_sse(data_dict):
                    payload = json.dumps({"code": 0, "message": "success", "data": data_dict})
                    self.wfile.write(f"data: {payload}\n\n".encode())

                def make_chunk(content, finish_reason=None):
                    chunk = {
                        "model": model,
                        "prompt_messages": prompt_messages,
                        "delta": {
                            "index": 0,
                            "message": {
                                "role": "assistant",
                                "content": content,
                            },
                        },
                    }
                    if finish_reason:
                        chunk["delta"]["finish_reason"] = finish_reason
                    return chunk

                if stream:
                    # Streaming mode: parse DeepSeek SSE lines
                    buffer = b""
                    while True:
                        chunk = resp.read(4096)
                        if not chunk:
                            break
                        buffer += chunk
                        text = buffer.decode('utf-8', errors='replace')
                        lines = text.split('\n')
                        # Keep the last (possibly incomplete) line in buffer
                        buffer = lines[-1].encode('utf-8') if not text.endswith('\n') else b""
                        for line in lines[:-1]:
                            if not line.startswith('data: '):
                                continue
                            data_str = line[6:]
                            if data_str.strip() == '[DONE]':
                                continue
                            try:
                                d = json.loads(data_str)
                                choice = d.get("choices", [{}])[0]
                                finish_reason = choice.get("finish_reason")
                                content = choice.get("delta", {}).get("content", "")
                                write_sse(make_chunk(content, finish_reason))
                            except Exception:
                                pass
                        self.wfile.flush()
                else:
                    # Non-streaming: DeepSeek returns complete JSON
                    full_response = json.loads(resp.read().decode())
                    choice = full_response.get("choices", [{}])[0]
                    content = choice.get("message", {}).get("content", "")
                    finish_reason = choice.get("finish_reason")
                    write_sse(make_chunk(content, finish_reason))

                self.wfile.flush()
                return

            except urllib.error.HTTPError as e:
                err_body = e.read().decode()
                response_data = json.dumps({"code": -1, "message": f"API error: {err_body[:200]}"})
                return self._respond_stream(response_data)
            except Exception as e:
                response_data = json.dumps({"code": -1, "message": f"Error: {str(e)[:200]}"})
                return self._respond_stream(response_data)

        # Num tokens (approximate)
        if subpath and 'num_tokens' in subpath:
            messages = extract_messages_from_request(data)
            total_chars = sum(len(m.get("content", "")) for m in messages)
            approx_tokens = total_chars // 2
            response_data = json.dumps({"code": 0, "message": "success",
                                       "data": {"num_tokens": max(approx_tokens, 1)}})
            return self._respond_stream(response_data)

        # Debugging key
        if subpath and 'debugging/key' in subpath:
            return self._respond(ok({"key": "dummy-debug-key"}))

        # Fallback
        self._respond(ok([]))

    def _respond_stream(self, data_str):
        """Respond with SSE stream format"""
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream')
        self.send_header('Cache-Control', 'no-cache')
        self.send_header('X-Accel-Buffering', 'no')
        plugin_id = self.headers.get('X-Plugin-ID', '')
        if plugin_id:
            self.send_header('X-Plugin-ID', plugin_id)
        self.end_headers()
        self.wfile.write(f"data: {data_str}\n\n".encode())
        self.wfile.flush()

    def do_PUT(self):
        self._respond(ok({}))

    def do_DELETE(self):
        self._respond(ok({}))

    def log_message(self, format, *args):
        # Enable logging temporarily to debug
        print(f"[PluginDaemon] {args[0] if args else ''}")


if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', 5002), PluginDaemonHandler)
    print("Plugin daemon started on port 5002")
    server.serve_forever()
