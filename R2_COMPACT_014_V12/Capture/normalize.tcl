# Capture 17.2: source this file in the Command Window of a new V12 design.
namespace eval ::r2v12 {
 variable spec
 set f [open [file join [file dirname [info script]] types.txt] r]
 set spec [split [string trim [read $f]] "\n"]
 close $f
}
proc ::r2v12::field {obj methods} {
 foreach method $methods {
  set z [DboTclHelper_sMakeCString]
  if {![catch {$obj $method $z}]} {
   set s [DboTclHelper_sGetConstCharPtr $z]
   if {$s ne ""} {return [string toupper $s]}
  }
 }
 return ""
}
proc ::r2v12::readType {pin st} {
 if {[catch {$pin GetPinType} n]} {set n [$pin GetPinType $st]}
 if {![string is integer -strict $n]} {error "Unexpected GetPinType result $n"}
 return $n
}
proc ::r2v12::scan {} {
 variable spec
 foreach line $spec {
  lassign $line cell num kind
  set wanted($cell,$num) $kind
  set need($cell) 1
 }
 set st [DboState]
 set sess $::DboSession_s_pDboSession
 DboSession -this $sess
 set design [$sess GetActiveDesign]
 if {$design eq "NULL"} {error "Open V12 DSN first"}
 set vi [$design NewViewsIter $st $::IterDefs_SCHEMATICS]
 for {set v [$vi NextView $st]} {$v ne "NULL"} {set v [$vi NextView $st]} {
  set sch [DboViewToDboSchematic $v]
  set pages [$sch NewPagesIter $st]
  for {set pg [$pages NextPage $st]} {$pg ne "NULL"} {set pg [$pages NextPage $st]} {
   set it [$pg NewPartInstsIter $st]
   for {set i [$it NextPartInst $st]} {$i ne "NULL"} {set i [$it NextPartInst $st]} {
    if {[catch {set placed [DboPartInstToDboPlacedInst $i]}] || $placed eq "NULL"} continue
    set part [$placed GetPart $st]
    if {$part eq "NULL"} continue
    set cell [field $part {GetName GetPartName}]
    if {![info exists need($cell)]} continue
    if {[info exists seen($cell)]} {
     if {$seen($cell) ne $part} {error "Duplicate cache entry $cell"}
     continue
    }
    set seen($cell) $part
    set pi [$part NewPinsIter $st]
    for {set pin [$pi NextPin $st]} {$pin ne "NULL"} {set pin [$pi NextPin $st]} {
     set num [field $pin {GetNumber GetPinNumber}]
     set key $cell,$num
     if {![info exists wanted($key)]} continue
     if {[info exists found($key)]} {error "Duplicate $key"}
     set found($key) [list $pin [readType $pin $st] $wanted($key) $part]
    }
    delete_DboSymbolPinsIter $pi
   }
   catch {delete_DboPagePartInstsIter $it}
  }
  catch {delete_DboSchematicPagesIter $pages}
 }
 catch {delete_DboLibViewsIter $vi}
 if {[array size found] != [array size wanted]} {
  foreach k [array names wanted] {if {![info exists found($k)]} {lappend missing $k}}
  error "STOP before changes. Matched [array size found]/[array size wanted]. Missing e.g. [lrange $missing 0 4]"
 }
 return [array get found]
}
proc ::r2v12::run {{action check}} {
 if {$action ni {check apply seeded verify}} {error "Use check, apply, seeded or verify"}
 array set data [scan]
 set st [DboState]
 puts "Matched [array size data] cache pins"
 if {$action in {seeded verify}} {
  foreach {k key} {passive V12_R_01,1 open_collector V12_U700,3} {
   set target($k) [lindex $data($key) 1]
  }
  if {$target(passive)==$target(open_collector)} {error "Check R1600 and U700 reference pins"}
  if {$action eq "seeded" && ($target(passive)==[lindex $data(V12_C_01,1) 1] || $target(open_collector)==[lindex $data(V12_U_21,3) 1])} {
   error "Seed types unchanged or already applied. Check reference pins."
  }
 } else {
  foreach k {passive open_collector} {
   set choices {}
   foreach var [info globals *] {
    if {[regexp -nocase "^Dbo.*(pin|value).*_[string map {_ _?} $k]\$" $var] && ![array exists ::$var] && [string is integer -strict [set ::$var]]} {
     lappend choices [set ::$var]
    }
   }
   set choices [lsort -unique $choices]
   if {[llength $choices]!=1} {error "No unambiguous $k enum. Use seeded procedure from README."}
   set target($k) [lindex $choices 0]
  }
 }
 if {$target(passive)==$target(open_collector)} {error "Invalid type mapping"}
 set todo {}
 foreach key [array names data] {
  lassign $data($key) pin old k part
  if {$old!=$target($k)} {lappend todo $key}
 }
 puts "Pending [llength $todo] / [array size data]. Passive=$target(passive) OC=$target(open_collector)"
 if {$action in {check verify}} {return [llength $todo]}
 set done {}
 if {[catch {
  foreach key $todo {
   lassign $data($key) pin old k part
   lappend done $key
   $pin SetPinType $target($k)
   if {[readType $pin $st]!=$target($k)} {error "Readback failed at $key"}
   catch {$part SetModified 1}
  }
 } msg]} {
  foreach key $done {
   lassign $data($key) pin old
   catch {$pin SetPinType $old}
  }
  error "$msg. Discard DSN without saving."
 }
 puts "Readback OK for [llength $done] changed pins. Save As a NEW DSN, reopen and verify."
}
puts "V12 ready. Run ::r2v12::run check"
