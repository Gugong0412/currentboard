"""All-sheet property display repair. No electrical or page layout changes."""
import copy
import csv
import json
import shutil
import xml.etree.ElementTree as ET
import zipfile
from export_capture_all import ROOT, SOURCE, checksum, csvfile, write_json, children, one, identifier
from build_capture_integrated import read, dump, flatten, props_edif
from capture_value_display import repair_value_displays, validate_value_displays
from render_capture_reference import Renderer

OLD=ROOT/'R2_CAPTURE_INTEGRATED_002'
OUT=ROOT/'R2_CAPTURE_VALUE_004'


def build():
    before={p.relative_to(SOURCE).as_posix():checksum(p) for p in SOURCE.rglob('*') if p.is_file()}
    OUT.mkdir(exist_ok=True)
    (OUT/'checks').mkdir(exist_ok=True)
    original=read((OLD/'R2_ALL_IN_ONE.edf').read_text(encoding='ascii'))
    tree=copy.deepcopy(original)
    repairs=repair_value_displays(tree)
    assert len(repairs)==379
    values=validate_value_displays(tree)
    # Independent recursive diff permits ONLY Value -> X_Value in propertyDisplay.
    differences=[]
    def diff(a,b,path=()):
        if isinstance(a,list):
            assert isinstance(b,list) and len(a)==len(b),path
            for i,(aa,bb) in enumerate(zip(a,b)):diff(aa,bb,path+(i,))
        elif a!=b:
            parent=original
            for i in path[:-1]:parent=parent[i]
            assert parent[0]=='propertyDisplay' and path[-1]==1 and a=='Value' and b=='X_Value',path
            differences.append(path)
    diff(original,tree)
    assert len(differences)==379
    target=OUT/'R2_ALL_IN_ONE.edf'
    target.write_text(dump(tree)+'\n',encoding='ascii')
    tree=read(target.read_text(encoding='ascii'))
    xml=ET.parse(ROOT/'R2_CAPTURE_ALL_001/evidence/native/verified_netlist.xml').getroot()
    native={(n.get('ref'),n.get('pin')):net.get('name') for net in xml.findall('./nets/net') for n in net.findall('node')}
    flat,parts,pages=flatten(tree,native)
    with (OLD/'checks/ALL_PART_PROPERTIES_UTF8.csv').open(encoding='utf-8-sig') as f:
        expected={r['Reference']:r for r in csv.DictReader(f)}
    assert set(values)==set(parts)==set(expected)
    for ref,p in parts.items():
        for field in ('Value','Population'):assert p[field]==expected[ref][field],(ref,field)
        assert values[ref]==p['Value']
    # Original bad display reference must be rejected by the new validator.
    try:validate_value_displays(original)
    except AssertionError:pass
    else:raise AssertionError('Broken display target was not detected')
    csvfile(OUT/'checks/VALUE_DISPLAY_CHECK.csv',repairs)
    csvfile(OUT/'checks/FLATTENED_PIN_NETS.csv',flat)
    for name in ('ALL_PART_PROPERTIES_UTF8.csv','ALL_PIN_NETS.csv','SOURCE_SHA256.json','HIERARCHICAL_PORTS.csv'):
        shutil.copy2(OLD/'checks'/name,OUT/'checks'/name)
    for folder in ('reference/kicad','reference/converted','reference/qa'):(OUT/folder).mkdir(parents=True,exist_ok=True)
    for f in (OLD/'reference/kicad').glob('*.svg'):shutil.copy2(f,OUT/'reference/kicad'/f.name)
    hierarchy=json.loads((OLD/'checks/HIERARCHY.json').read_text(encoding='utf-8'))
    for row in hierarchy:
        sheet=row['Sheet']
        im=Renderer(target,cell='X_'+sheet).render(OUT/'reference/converted'/f'{sheet}.svg')
        if sheet in ('B1','B5_VCI','B7_VCI','B11_CORE'):im.save(OUT/'reference/qa'/f'{sheet}.png')
    Renderer(target).render(OUT/'reference/converted/DDI_Phase2_2_R2.svg')
    viewer=(OLD/'COMPARE.html').read_text(encoding='utf-8')
    viewer=viewer.replace('통합 변환 비교','전체 Value 표시 수정본 004').replace('참조번호/Value 표시 정의 보완','참조번호 유지 · Value 내부 식별자 참조 수정')
    viewer=viewer.replace("'checks/'+p.name+'_pins.csv'","'checks/FLATTENED_PIN_NETS.csv'")
    (OUT/'COMPARE.html').write_text(viewer,encoding='utf-8')
    vci_original=read((ROOT/'R2_VCI_LAYOUT_REVIEW_003/VCI_COMPLETE.edf').read_text(encoding='ascii'))
    vci=copy.deepcopy(vci_original)
    vci_repairs=repair_value_displays(vci)
    assert len(validate_value_displays(vci))==len(vci_repairs)==22
    vci_target=OUT/'VCI_COMPLETE.edf'
    vci_target.write_text(dump(vci)+'\n',encoding='ascii')
    Renderer(vci_target).render(OUT/'VCI_COMPLETE.svg').save(OUT/'reference/qa/VCI_COMPLETE.png')
    assert before=={p.relative_to(SOURCE).as_posix():checksum(p) for p in SOURCE.rglob('*') if p.is_file()}
    summary=dict(status='PASS_DISPLAY_REFERENCES_AND_NATIVE_CONNECTIVITY_CAPTURE_NOT_TESTED',
      parts=len(parts),pins=len(native),pages=pages,leaf_pages=len(hierarchy),named_nets=len({n for n in native.values() if not n.startswith('unconnected-')}),
      nc_pins=sum(n.startswith('unconnected-') for n in native.values()),corrected_value_displays=len(repairs),
      vci_standalone_corrected_displays=len(vci_repairs),source_files_unchanged=len(before),
      changes='Only propertyDisplay Value -> X_Value; geometry and circuit properties unchanged',
      checks=['Recursive EDIF comparison: only 379 display identifiers changed',
              'Each display identifier resolves to both symbol and instance Value',
              'Actual hierarchical connectivity flattened and compared to native KiCad XML',
              'All Value and Population fields unchanged','Original invalid display references rejected'],
      limitations=['New 004 actual Capture 17.2 import and display not tested',
                   'No additional page consolidation in this display-only revision'],
      edif_sha256=checksum(target))
    write_json(OUT/'checks/VALIDATION.json',summary)
    print(json.dumps(summary,ensure_ascii=False,indent=2))


def package():
    files=sorted(p for p in OUT.rglob('*') if p.is_file() and 'qa' not in p.relative_to(OUT).parts and p.name!='PACKAGE_SHA256.json')
    manifest={p.relative_to(OUT).as_posix():checksum(p) for p in files}
    write_json(OUT/'PACKAGE_SHA256.json',manifest)
    files.append(OUT/'PACKAGE_SHA256.json')
    dest=ROOT/'R2_Capture17_Value_004.zip'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files:z.write(p,p.relative_to(OUT).as_posix())
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        for p in files:assert z.read(p.relative_to(OUT).as_posix())==p.read_bytes()
    print('Package verified:',dest.name,len(files),'files')


if __name__=='__main__':
    build()
    package()
