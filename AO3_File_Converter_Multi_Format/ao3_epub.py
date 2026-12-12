#!/usr/bin/env python3
"""AO3-specific HTML parsing and EPUB generation.

This module preserves the working EPUB path from the earlier GUI prototype.
It intentionally has no GUI or optional-format dependency.
"""
import html
import os
import re
import uuid
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlparse
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup, NavigableString, Tag

CSS = '''body{font-family:serif;line-height:1.4}h1,h2{text-align:center} .meta dl.tags dt{font-weight:bold;margin-top:.6em}.meta dl.tags dd{margin-left:1em} .userstuff blockquote{margin:1em} img{max-width:100%;height:auto} .byline{text-align:center}'''
NS = 'http://www.idpf.org/2007/opf'
DC = 'http://purl.org/dc/elements/1.1/'
XHTML = 'http://www.w3.org/1999/xhtml'
VALID_TAGS = {'a','abbr','b','blockquote','br','cite','code','dd','del','div','dl','dt','em','h1','h2','h3','h4','h5','h6','hr','i','img','li','ol','p','pre','q','s','small','span','strong','sub','sup','table','tbody','td','th','thead','tr','u','ul'}
VOID = {'br','hr','img'}
ATTRS = {'class','id','title','href','src','alt','colspan','rowspan','lang','dir','style'}
MIME = {'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.gif':'image/gif','.svg':'image/svg+xml','.webp':'image/webp'}

def text(node):
    return node.get_text(' ', strip=True) if node else ''

def parse_ao3(path):
    soup = BeautifulSoup(path.read_text(encoding='utf-8-sig'), 'html.parser')
    preface = soup.find(id='preface')
    chapters = soup.find(id='chapters')
    if not preface or not chapters:
        raise ValueError('Not an AO3 Download > HTML file (preface or chapters missing).')
    title = text(preface.find('h1')) or path.stem
    byline = preface.find(class_='byline')
    authors = [text(a) for a in byline.find_all('a')] if byline else []
    if not authors:
        authors = [text(byline) or 'Anonymous']
    fields = {}
    tags = preface.find('dl', class_='tags')
    if tags:
        for dt in tags.find_all('dt'):
            dd = dt.find_next_sibling('dd')
            if dd:
                fields[text(dt).rstrip(':').lower()] = [text(a) for a in dd.find_all('a')] or [text(dd)]
    work_id = None
    for a in soup.find_all('a', href=True):
        m = re.search(r'(?:archiveofourown\.org)?/works/(\d+)', a['href'])
        if m:
            work_id = m.group(1); break
    if not work_id:
        for candidate in (str(soup.find('meta', attrs={'name':'ao3WorkId'})), str(soup.find('link', rel='canonical'))):
            m = re.search(r'(?:works/|content=["\'])(\d{3,})', candidate)
            if m: work_id = m.group(1); break
    summary = preface.find(class_='summary')
    summary_text = text(summary)
    language = (fields.get('language') or ['en'])[0]
    # Preserve original preface markup and chapter content rather than re-creating AO3 labels.
    sections = [('Preface', preface)]
    # AO3 multi-chapter downloads contain a repeating sequence:
    # <div class="meta group"> chapter heading/notes, <div class="userstuff"> story,
    # and sometimes <div class="meta" id="endnotesN"> chapter endnotes.
    # Group all three into one chapter to preserve reading order and notes.
    children = [child for child in chapters.children if isinstance(child, Tag)]
    chapter_groups = []
    current = []
    for child in children:
        cls = child.get('class', [])
        heading = child.find(['h2','h3'], class_=lambda x: x and 'heading' in x.split())
        starts = ('meta' in cls and 'group' in cls and heading is not None)
        if starts and current:
            chapter_groups.append(current)
            current = []
        current.append(child)
    if current:
        chapter_groups.append(current)
    if len(chapter_groups) > 1:
        for n, group in enumerate(chapter_groups, 1):
            heading = group[0].find(['h2','h3'])
            sections.append((text(heading) or f'Chapter {n}', group))
    else:
        sections.append(('Work', chapters))
    afterword = soup.find(id='afterword')
    if afterword: sections.append(('Afterword', afterword))
    # Preserve AO3-specific inline style definitions (including work skins).
    styles = '\n'.join(tag.get_text() for tag in soup.find_all('style'))
    return dict(title=title, authors=authors, fields=fields, summary=summary_text,
                language=language, work_id=work_id, sections=sections, styles=styles, source=path)

def xhtml_fragment(node, assets):
    def convert(n):
        if isinstance(n, NavigableString): return html.escape(str(n), quote=False)
        if not isinstance(n, Tag): return ''
        if n.name not in VALID_TAGS:
            return ''.join(convert(c) for c in n.children)
        attrs = []
        for key, val in n.attrs.items():
            if key not in ATTRS or key.startswith('on'): continue
            if key == 'class': val = ' '.join(val)
            if key == 'src' and n.name == 'img':
                parsed = urlparse(str(val))
                if parsed.scheme or str(val).startswith('//'):
                    # Do not silently fetch remote images: offline conversion only.
                    return ''
                candidate = (assets['base'] / unquote(parsed.path)).resolve()
                try: candidate.relative_to(assets['base'].resolve())
                except ValueError: return ''
                if not candidate.is_file() or candidate.suffix.lower() not in MIME: return ''
                if candidate.stat().st_size > 20 * 1024 * 1024: return ''
                name = f'images/image{len(assets["files"])+1}{candidate.suffix.lower()}'
                assets['files'].append((name,candidate))
                val = name
            if key == 'href' and (re.match(r'(?i)javascript:', str(val)) or str(val).startswith('#')): continue
            attrs.append(f' {key}="{html.escape(str(val), quote=True)}"')
        tag = n.name
        if tag in VOID: return f'<{tag}{"".join(attrs)}/>'
        return f'<{tag}{"".join(attrs)}>'+''.join(convert(c) for c in n.children)+f'</{tag}>'
    if isinstance(node, list): return ''.join(convert(n) for n in node)
    return convert(node)

def safe_name(s):
    return (re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', s).strip(' .') or 'Untitled')[:130]

def make_epub(source, target):
    data = parse_ao3(source)
    bookid = 'urn:uuid:' + str(uuid.uuid5(uuid.NAMESPACE_URL, 'https://archiveofourown.org/works/' + (data['work_id'] or source.name)))
    assets = {'base':source.parent, 'files':[]}
    docs = []
    for i,(label,node) in enumerate(data['sections']):
        body = xhtml_fragment(node, assets)
        docs.append((f'section{i+1}.xhtml',label, f'<?xml version="1.0" encoding="utf-8"?>\n<html xmlns="{XHTML}"><head><title>{html.escape(label)}</title><link rel="stylesheet" type="text/css" href="style.css"/></head><body>{body}</body></html>'.encode('utf-8')))
    ET.register_namespace('',NS); ET.register_namespace('dc',DC)
    package = ET.Element(f'{{{NS}}}package', {'version':'3.0','unique-identifier':'bookid'})
    md = ET.SubElement(package,f'{{{NS}}}metadata')
    def dc(name,value,attr=None):
        e=ET.SubElement(md,f'{{{DC}}}{name}',attr or {});e.text=value
    dc('identifier',bookid,{'id':'bookid'}); dc('title',data['title']); dc('language','en' if data['language'].lower()=='english' else data['language'])
    for author in data['authors']: dc('creator',author)
    dc('publisher','Archive of Our Own')
    dc('subject','Fanworks')
    if data['summary']: dc('description',data['summary'])
    for label,values in data['fields'].items():
        if label not in {'language','stats','collections','series'}:
            for value in values:
                dc('subject',value)
    if data['work_id']:
        # Candidate FanFicFare-style key. Must be checked against exact AvesO3 parser implementation.
        ET.SubElement(md,f'{{{NS}}}meta',{'name':'ao3WorkId','content':data['work_id']})
        dc('identifier','https://archiveofourown.org/works/'+data['work_id'])
    manifest=ET.SubElement(package,f'{{{NS}}}manifest')
    ET.SubElement(manifest,f'{{{NS}}}item',{'id':'nav','href':'nav.xhtml','media-type':'application/xhtml+xml','properties':'nav'})
    ET.SubElement(manifest,f'{{{NS}}}item',{'id':'css','href':'style.css','media-type':'text/css'})
    spine=ET.SubElement(package,f'{{{NS}}}spine')
    for i,(filename,_,_) in enumerate(docs):
        id_=f'item{i+1}'
        ET.SubElement(manifest,f'{{{NS}}}item',{'id':id_,'href':filename,'media-type':'application/xhtml+xml'})
        ET.SubElement(spine,f'{{{NS}}}itemref',{'idref':id_})
    for i,(filename,path) in enumerate(assets['files']):
        ET.SubElement(manifest,f'{{{NS}}}item',{'id':f'img{i+1}','href':filename,'media-type':MIME[path.suffix.lower()]})
    navlinks=''.join(f'<li><a href="{filename}">{html.escape(label)}</a></li>' for filename,label,_ in docs)
    nav=f'<?xml version="1.0" encoding="utf-8"?><html xmlns="{XHTML}" xmlns:epub="http://www.idpf.org/2007/ops"><head><title>Contents</title></head><body><nav epub:type="toc" id="toc"><h1>Contents</h1><ol>{navlinks}</ol></nav></body></html>'
    target.parent.mkdir(parents=True,exist_ok=True)
    tmp=target.with_suffix('.epub.part')
    try:
        with zipfile.ZipFile(tmp,'w') as z:
            z.writestr('mimetype','application/epub+zip',compress_type=zipfile.ZIP_STORED)
            z.writestr('META-INF/container.xml','<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
            z.writestr('OEBPS/content.opf',ET.tostring(package,encoding='utf-8',xml_declaration=True))
            z.writestr('OEBPS/style.css',CSS + '\n' + data['styles'])
            z.writestr('OEBPS/nav.xhtml',nav)
            for filename,_,content in docs: z.writestr('OEBPS/'+filename,content)
            for filename,path in assets['files']: z.write(path,'OEBPS/'+filename)
        validate_epub(tmp)
        os.replace(tmp,target)
    finally:
        if tmp.exists(): tmp.unlink()
    return data

def validate_epub(path):
    with zipfile.ZipFile(path) as z:
        if z.namelist()[0]!='mimetype' or z.read('mimetype')!=b'application/epub+zip': raise ValueError('Invalid EPUB container')
        opf=ET.fromstring(z.read('OEBPS/content.opf'))
        if not opf.findall(f'.//{{{NS}}}itemref'): raise ValueError('No reading spine')
        for name in z.namelist():
            if name.endswith(('.xhtml','.opf','.xml')): ET.fromstring(z.read(name))
    return True

