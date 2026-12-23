import sys, commons as C
sys.stdout.reconfigure(encoding="utf-8")
for p in sys.argv[1:]:
    for name, n in C.allcats(p):
        if n: print(f"{n}\t{name}")
