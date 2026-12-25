import struct
def parse(b):
    o=0
    def u32():
        nonlocal o; v=struct.unpack_from("<I",b,o)[0]; o+=4; return v
    def st():
        nonlocal o; n=struct.unpack_from("<H",b,o)[0]; o+=2; s=b[o:o+n].decode("utf-8"); o+=n; return s
    d={"ver":u32(),"faction":st(),"mode":st(),"flag":b[o]}; o+=1
    n=u32(); d["units"]=[]
    for i in range(n):
        u={"key":st(),"raw":b[o:o+15]}; o+=15
        c=u32(); u["items"]=[]
        for j in range(c):
            t=b[o]; o+=1; u["items"].append((t,st()))
        u["mount"]=st(); d["units"].append(u)
    d["tail"]=b[o:]
    return d
def dump(d):
    s=lambda x: struct.pack("<H",len(x.encode()))+x.encode()
    b=struct.pack("<I",d["ver"])+s(d["faction"])+s(d["mode"])+bytes([d["flag"]])+struct.pack("<I",len(d["units"]))
    for u in d["units"]:
        b+=s(u["key"])+u["raw"]+struct.pack("<I",len(u["items"]))+b"".join(bytes([t])+s(k) for t,k in u["items"])+s(u["mount"])
    return b+d["tail"]
