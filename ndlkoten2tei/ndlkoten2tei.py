from lxml import etree
import sys
import os
import re
import json
import glob

xml_file = 'ndlkoten2tei_template.xml'
tree = etree.parse(xml_file)
root = tree.getroot()
ns = {'tei':'http://www.tei-c.org/ns/1.0'}

el_body_p = root.xpath('/tei:TEI/tei:text/tei:body/tei:p', namespaces=ns)[0]

el_facsimile = root.xpath('/tei:TEI/tei:facsimile', namespaces=ns)[0]
      

ndl_json_dir = sys.argv[1]

ndl_jsons = glob.glob(sys.argv[1]+'/'+sys.argv[1]+'/json/*.json')
ndl_jsons.sort()

all_data = []
for ndl_json in ndl_jsons:
    page_data = {}
    page_data["lines"] = []
    with open(ndl_json,'r', encoding='utf-8') as f:
        json_data = json.load(f)
    
    for content in json_data['contents']:
        line_data = {}
        l_x = content["boundingBox"][0][0]
        l_y = content["boundingBox"][0][1]
        l_x2 = content["boundingBox"][3][0]
        l_y2 = content["boundingBox"][3][1]        
        line_data['rect'] = [l_x,l_y,l_x2,l_y2]
        line_data['text'] = content["text"]
        line_data['n'] = content["id"]
        page_data["lines"].append(line_data)
    page_data["imginfo"] = json_data["imginfo"]
    all_data.append(page_data)

all_dict = {}
pn = 0
for page in all_data:
    pn += 1
    pnt = str(pn).zfill(4)
    iname = page['imginfo']['img_name']
    lines = page['lines']
    all_dict[iname] = {}
    lines_dict = {}
    el_surface = etree.SubElement(el_facsimile, 'surface')
    el_graphic = etree.SubElement(el_surface, 'graphic')
    image_path = sys.argv[1]+'/img/'+iname
    el_graphic.set('url', image_path)
    iwidth = page['imginfo']['img_width']
    iheight = page['imginfo']['img_height']
    el_graphic.set('width', str(iwidth)+'px')
    el_graphic.set('height', str(iheight)+'px')
    ln = 0
    for line in lines:
        nid = line['n']
        lnt = str(nid).zfill(3)
        plnt = 'L'+pnt+'_'+lnt
        zone_x = line['rect'][0]
        zone_y = line['rect'][1]
        zone_x2 = line['rect'][2]
        zone_y2 = line['rect'][3]
        string = line['text']
        
        el_zone = etree.fromstring('<zone xml:id="'+plnt+'" ulx="'+str(zone_x)+'" uly="'+str(zone_y)+'" lrx="'+str(zone_x2)+'" lry="'+str(zone_y2)+'"/>')
        el_surface.append(el_zone)
        lines_dict[nid] = string+'\t'+plnt+'\t'

    el_pb = etree.fromstring('<pb n="'+iname+'" facs="#'+iname+'"/>')
    el_body_p.append(el_pb)
    txt_lb = ''
    for k,v in lines_dict.items():
        lb_list = v.split('\t')
        el_lb = etree.fromstring('<lb n="'+str(k)+'" facs="#'+lb_list[1]+'" />')
        el_lb.tail = lb_list[0]
        el_body_p.append(el_lb)

print (etree.tostring(root,encoding="utf-8", pretty_print=True, xml_declaration=True, with_tail=True).decode("utf-8"))
