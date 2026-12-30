import tkinter
t=tkinter.Tcl()
t.eval('source Capture/normalize.tcl')
t.eval("""
proc DboState {} {return ok}
proc DboSession args {}
set DboSession_s_pDboSession session
set IterDefs_SCHEMATICS 1
set DboValue_PIN_PASSIVE 12
set DboValue_PIN_OPEN_COLLECTOR 15
proc DboTclHelper_sMakeCString {} {return tmp}
proc DboTclHelper_sGetConstCharPtr args {return $::tmp}
proc DboViewToDboSchematic args {return sch}
proc DboPartInstToDboPlacedInst i {return $i}
proc delete_DboSymbolPinsIter args {}
proc pop {var} {upvar #0 $var q; if {![llength $q]} {return NULL}; set a [lindex $q 0];set q [lrange $q 1 end];return $a}
foreach l $::r2v12::spec {
 lassign $l cell num k
 lappend pins($cell) $cell,$num
 set ty($cell,$num) [expr {$k eq "passive"?3:4}]
}
proc unknown {cmd args} {
 switch [lindex $args 0] {
  GetActiveDesign {return design}
  NewViewsIter {set ::vv view;return vi}
  NextView {return [pop vv]}
  NewPagesIter {set ::pp page;return pages}
  NextPage {return [pop pp]}
  NewPartInstsIter {set ::ii [array names ::pins];return it}
  NextPartInst {return [pop ii]}
  GetPart {return $cmd}
  GetName {set ::tmp $cmd}
  NewPinsIter {set ::qq $::pins($cmd);return pi}
  NextPin {return [pop qq]}
  GetNumber {set ::tmp [lindex [split $cmd ,] 1]}
  GetPinType {return $::ty($cmd)}
  SetPinType {set ::ty($cmd) [lindex $args 1]}
  default {error "unsupported $args"}
 }
}
""")
assert t.eval('::r2v12::run check')=='323'
t.eval('::r2v12::run apply')
assert t.eval('::r2v12::run check')=='0'
t.eval('foreach key [array names ty] {set ty($key) 3};set ty(V12_R_01,1) 12;set ty(V12_U700,3) 15;::r2v12::run seeded')
assert t.eval('::r2v12::run verify')=='0'
assert t.eval('unset pins(V12_U700); catch {::r2v12::run apply}')=='1'

# Simulate Capture view names. Unknown names must never pass preflight.
for name,expected in [
 ('"$cmd.normal"',323), ('"$cmd.NORMAL : C:/EDA/design.dsn"',323),
 ('[string map {V12_R_05 V12_R_O5} "$cmd.NORMAL"]',321),
 ('"$cmd.NORMAL.bak"',0)]:
 t.eval('set ::ii {}; set ::pins(V12_U700) V12_U700,3')
 t.eval('proc unknown {cmd args} {'+t.eval('info body unknown').replace('GetName {set ::tmp $cmd}', 'GetName {set ::tmp '+name+'}')+'}')
 t.eval('set before [array get ty]; set ::r2v12::diagnostic 1; unset -nocomplain ::r2v12::counts; catch {::r2v12::run check} result')
 assert t.eval('expr {$before eq [array get ty]}')=='1'
 print(name,t.eval('set result'))
 assert (t.eval('set result')=='0' if expected==323 else f'Matched {expected}/323' in t.eval('set result'))
 t.eval('proc unknown {cmd args} {'+t.eval('info body unknown').replace('GetName {set ::tmp '+name+'}', 'GetName {set ::tmp $cmd}')+'}')
