# Read-only diagnostic. No SetPinType, DSN save or automatic network access.
namespace eval ::r2v12 {variable folder [file dirname [file normalize [info script]]]}
source [file join $::r2v12::folder normalize.tcl]
proc ::r2v12::diagnose {} {
 variable folder
 variable diagnostic
 variable counts
 variable examples
 unset -nocomplain counts
 set examples {}
 set diagnostic 1
 set failed [catch {::r2v12::run check} msg]
 set diagnostic 0
 set lines [list "V12.2 read-only check / Tcl [info patchlevel]" "No changes applied."]
 foreach k [lsort [array names counts]] {lappend lines "$k count = $counts($k)"}
 foreach line $examples {
  if {![regexp {^(Instance|MatchedPin|SkippedInstance|NullPart) = } $line]} {lappend lines $line}
 }
 if {$failed} {
  if {![regexp {^(STOP before changes|No unambiguous|Duplicate cache entry|Open V12 DSN|Duplicate V12_)} $msg]} {
   puts "Capture error: $msg"
   set msg "Capture API error. See Command Window."
  }
  lappend lines "STOP: $msg"
 } else {lappend lines "Matched 323 / 323. Pending $msg"}
 set report [join $lines "\n"]
 puts $report
 set path [file join $folder V12_DIAG.txt]
 if {[catch {set f [open $path w]; puts $f $report; close $f}]} {
  puts "Cannot write report. Copy the Command Window output."
 } else {puts "Report: $path"}
}
::r2v12::diagnose
