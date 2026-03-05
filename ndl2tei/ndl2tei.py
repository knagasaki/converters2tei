from lxml import etree
import sys
import os
import re
import imagesize

xml_file = 'ndl2tei_template.xml'
tree = etree.parse(xml_file)
root = tree.getroot()
#root.set("xmlns", "http://www.tei-c.org/ns/1.0")
#print(f"Root tag: {root.tag}")
#for elem in root.iter():
#    #print(f"Tag: {elem.tag}, Text: {elem.text}")

ns = {'tei':'http://www.tei-c.org/ns/1.0'}
#for i in root.xpath('/tei:TEI/tei:text/tei:body/tei:p', namespaces=ns):
#    #print (i.text)

el_body_p = root.xpath('/tei:TEI/tei:text/tei:body/tei:p', namespaces=ns)[0]

el_facsimile = root.xpath('/tei:TEI/tei:facsimile', namespaces=ns)[0]
      

ndl_xml = sys.argv[1]

ndl_tree = etree.parse(ndl_xml)
ndl_root = ndl_tree.getroot()

pages = ndl_root.xpath('.//PAGE')

all_dict = {}
pn = 0
for page in pages:
    pn += 1
    pnt = str(pn).zfill(4)
    iname = page.get('IMAGENAME')
    lines = page.xpath('.//LINE')
    all_dict[iname] = {}
    lines_dict = {}
    el_surface = etree.SubElement(el_facsimile, 'surface')
    el_graphic = etree.SubElement(el_surface, 'graphic')
    image_path = "pred_img/"+iname
    el_graphic.set('url', image_path)
    iwidth, iheight = imagesize.get(image_path)
    #with Image.open(image_path) as img:
    #    iwidth, iheight = img.size
    el_graphic.set('width', str(iwidth)+'px')
    el_graphic.set('height', str(iheight)+'px')
    ln = 0
    for line in lines:
        ln += 1
        lnt = str(ln).zfill(3)
        plnt = 'L'+pnt+'_'+lnt
        line_type = line.get('TYPE')
        #X="1718" Y="1731" WIDTH="34" HEIGHT="626"
        zone_x = line.get('X')
        zone_y = line.get('Y')
        zone_w = line.get('WIDTH')
        zone_h = line.get('HEIGHT')
        zone_x2 = int(zone_x)+int(zone_w)
        zone_y2 = int(zone_y)+int(zone_h)
        #<zone xml:id="m01p004z01" lry="393" lrx="1026" uly="319" ulx="984"/>
        el_zone = etree.fromstring('<zone xml:id="'+plnt+'" ulx="'+str(zone_x)+'" uly="'+str(zone_y)+'" lrx="'+str(zone_x2)+'" lry="'+str(zone_y2)+'"/>')
        el_surface.append(el_zone)
        if line_type == "本文" or line_type == "割注" or line_type=="広告文字":
            order = int(line.get('ORDER'))
            string = line.get('STRING')
            conf = line.get('CONF')
            line_type_val = ''
            if conf =="None":
                conf = 0
            if not line_type == "本文":
                line_type_val = line_type
            lines_dict[order] = string+'\t'+plnt+'\t'+str(conf)+'\t'+line_type_val
    lines_dict_sorted = dict(sorted(lines_dict.items()))

    #all_dict[iname] = lines_dict_sorted
    el_pb = etree.fromstring('<pb n="'+iname+'" facs="#'+iname+'"/>')
    #print (el_pb)
    el_body_p.append(el_pb)
    txt_lb = ''
    for k,v in lines_dict_sorted.items():
        lb_list = v.split('\t')
        type_val = ''
        if not lb_list[3] == "":
            type_val = 'type="'+lb_list[3]+'"'
        el_lb = etree.fromstring('<lb n="'+str(k)+'" facs="#'+lb_list[1]+'" cert="'+lb_list[2]+'" '+type_val+'/>')
        el_lb.tail = lb_list[0]
        el_body_p.append(el_lb)

    '''
    if not txt_lb == '':

        print (txt_lb)
        el_lb = etree.fromstring(txt_lb)
        el_body_p.append(el_lb)
    '''
    #print (iname)
    
    #print (all_dict[iname])

print (etree.tostring(root,encoding="utf-8", pretty_print=True, xml_declaration=True, with_tail=True).decode("utf-8"))

'''
print(f"Root tag: {ndl_root.tag}")
for elem in ndl_root.iter():
    print(f"Tag: {elem.tag}, Text: {elem.text}")
'''