import hashlib
import base64
from fastapi import APIRouter, Query, HTTPException
from fastapi.responses import PlainTextResponse
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from app.core.config import settings

router = APIRouter(tags=["企业微信"])


def _decrypt_aes(encoding_aes_key: str, echostr: str) -> str:
    """
    解密企业微信的 AES 加密 echostr。

    加密格式：AES_Encrypt(random_16bytes + msg_len(4bytes big-endian) + msg + corpid)
    """
    # EncodingAESKey: 43 chars base64 → 补齐 = → 解码 → 32 bytes AES key
    aes_key_b64 = encoding_aes_key + "="
    aes_key = base64.b64decode(aes_key_b64)

    # echostr 是 base64 编码的密文
    ciphertext = base64.b64decode(echostr)

    # AES-256-CBC 解密，IV 取密钥前 16 字节
    iv = aes_key[:16]
    cipher = Cipher(algorithms.AES(aes_key), modes.CBC(iv))
    decryptor = cipher.decryptor()
    padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()

    # 去除 PKCS7 填充
    unpadder = padding.PKCS7(256).unpadder()
    plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()

    # 解析：前 16 字节随机串，接着 4 字节网络字节序长度，接着消息内容，最后是 corpid
    # msg_len 从第 16 字节开始，4 字节 big-endian
    msg_len_bytes = plaintext[16:20]
    msg_len = int.from_bytes(msg_len_bytes, byteorder="big")
    msg = plaintext[20:20 + msg_len]

    return msg.decode("utf-8")


@router.get("/callback", response_class=PlainTextResponse)
def verify_url(
    msg_signature: str = Query(..., alias="msg_signature"),
    timestamp: str = Query(...),
    nonce: str = Query(...),
    echostr: str = Query(...),
):
    """
    企业微信回调 URL 验证接口（支持 AES 加密模式和明文模式）。

    签名规则：SHA1(sorted(token, timestamp, nonce, echostr))
    """
    token = settings.WEWORK_TOKEN
    if not token:
        raise HTTPException(status_code=400, detail="WEWORK_TOKEN 未配置")

    # 签名验证：将 token、timestamp、nonce、echostr 字典序排序后拼接，计算 SHA1
    sort_list = sorted([token, timestamp, nonce, echostr])
    sort_str = "".join(sort_list)
    signature = hashlib.sha1(sort_str.encode("utf-8")).hexdigest()

    if signature != msg_signature:
        raise HTTPException(status_code=403, detail="签名验证失败")

    # 如果有 EncodingAESKey，需要解密 echostr
    if settings.WEWORK_ENCODING_AES_KEY:
        try:
            decrypted = _decrypt_aes(settings.WEWORK_ENCODING_AES_KEY, echostr)
            return PlainTextResponse(decrypted)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"AES 解密失败: {str(e)}")

    # 明文模式：直接返回 echostr
    return PlainTextResponse(echostr)
