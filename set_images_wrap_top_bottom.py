#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE = Path(r'd:/大学学习/vscode/AI+团建')
INPUT = BASE / 'AI团务管理平台-项目阐述报告_校赛版_v9_格式规范版.docx'
OUTPUT = BASE / 'AI团务管理平台-项目阐述报告_校赛版_v9_格式规范版_图片上下环绕.docx'

NS = {
    'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'pic': 'http://schemas.openxmlformats.org/drawingml/2006/picture',
}

doc = Document(INPUT)
converted = 0

for drawing in doc._element.xpath('.//w:drawing'):
    inlines = drawing.xpath('./wp:inline')
    for inline in inlines:
        anchor = OxmlElement('wp:anchor')
        anchor.set('distT', '0')
        anchor.set('distB', '0')
        anchor.set('distL', '114300')
        anchor.set('distR', '114300')
        anchor.set('simplePos', '0')
        anchor.set('relativeHeight', '251658240')
        anchor.set('behindDoc', '0')
        anchor.set('locked', '0')
        anchor.set('layoutInCell', '1')
        anchor.set('allowOverlap', '1')

        simple_pos = OxmlElement('wp:simplePos')
        simple_pos.set('x', '0')
        simple_pos.set('y', '0')

        pos_h = OxmlElement('wp:positionH')
        pos_h.set('relativeFrom', 'column')
        align_h = OxmlElement('wp:align')
        align_h.text = 'center'
        pos_h.append(align_h)

        pos_v = OxmlElement('wp:positionV')
        pos_v.set('relativeFrom', 'paragraph')
        pos_offset = OxmlElement('wp:posOffset')
        pos_offset.text = '0'
        pos_v.append(pos_offset)

        wrap = OxmlElement('wp:wrapTopAndBottom')

        extent = inline.find(qn('wp:extent'))
        effect_extent = inline.find(qn('wp:effectExtent'))
        doc_pr = inline.find(qn('wp:docPr'))
        c_nv = inline.find(qn('wp:cNvGraphicFramePr'))
        graphic = inline.find(qn('a:graphic'))

        anchor.append(simple_pos)
        anchor.append(pos_h)
        anchor.append(pos_v)
        if extent is not None:
            anchor.append(deepcopy(extent))
        if effect_extent is not None:
            anchor.append(deepcopy(effect_extent))
        anchor.append(wrap)
        if doc_pr is not None:
            anchor.append(deepcopy(doc_pr))
        if c_nv is not None:
            anchor.append(deepcopy(c_nv))
        if graphic is not None:
            anchor.append(deepcopy(graphic))

        drawing.remove(inline)
        drawing.append(anchor)
        converted += 1

doc.save(OUTPUT)
print('converted', converted)
print(OUTPUT)
