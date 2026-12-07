; Export forwarders: each jumps through p_tbl[i], filled from the system d3d12.dll in Init().
EXTERN p_tbl:QWORD
.code
STUB MACRO n
Stub&n PROC
    jmp QWORD PTR [p_tbl + n*8]
Stub&n ENDP
ENDM
STUB 0
STUB 1
STUB 2
STUB 3
STUB 4
STUB 5
STUB 6
STUB 7
STUB 9
STUB 10
STUB 11
STUB 12
STUB 13
STUB 14
STUB 15
STUB 16
STUB 17
END
