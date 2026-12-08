"""Repair EDIF property identifier references without changing values or geometry."""
from build_capture_integrated import children, one, identifier, readable


def repair_value_displays(tree):
    fixed=[]
    for cell in children(one(tree,'library'),'cell'):
        view=one(cell,'view')
        if children(view,'contents'):
            continue
        iface=one(view,'interface')
        properties={readable(p[1]):p for p in children(iface,'property')}
        if 'Value' not in properties:
            continue  # Graphical-only KiCad PWR_FLAG markers.
        sym=one(iface,'symbol')
        target=identifier(properties['Value'][1])
        displays=children(sym,'propertyDisplay')
        assert len(displays)==1, identifier(cell[1])
        old=displays[0][1]
        assert old in ('Value',target), (identifier(cell[1]),old)
        displays[0][1]=target
        assert one(sym,'keywordDisplay')[1]=='designator'
        fixed.append({'Cell':identifier(cell[1]),'OldDisplayTarget':old,'NewDisplayTarget':target,
                      'Value':one(properties['Value'],'string')[1]})
    return fixed


def validate_value_displays(tree):
    cells={identifier(c[1]):c for c in children(one(tree,'library'),'cell')}
    checked={}
    for parent in cells.values():
        content=children(one(parent,'view'),'contents')
        if not content:continue
        for page in children(content[0],'page'):
            for inst in children(page,'instance'):
                cell=cells[one(one(inst,'viewRef'),'cellRef')[1]]
                if children(one(cell,'view'),'contents'):continue
                iface=one(one(cell,'view'),'interface')
                sym=one(iface,'symbol')
                properties={identifier(p[1]):p for p in children(iface,'property')}
                vd=one(sym,'propertyDisplay')
                assert vd[1] in properties, ('undefined propertyDisplay target',vd[1])
                prop=properties[vd[1]]
                assert readable(prop[1])=='Value'
                instance_properties={identifier(p[1]):p for p in children(inst,'property')}
                assert vd[1] in instance_properties
                value=one(prop,'string')[1]
                assert one(instance_properties[vd[1]],'string')[1]==value
                ref=one(inst,'designator')[1]
                assert one(iface,'designator')[1]==ref
                assert one(sym,'keywordDisplay')[1]=='designator'
                assert ref not in checked
                checked[ref]=str(value)
    return checked
