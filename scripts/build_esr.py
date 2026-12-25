import zipfile, pickle, numpy as np, onnx
from onnx import helper, TensorProto, numpy_helper
P="sr/realesr-general-x4v3.pth"
z=zipfile.ZipFile(P); names=z.namelist(); root=names[0].split('/')[0]
class Stor:
    def __init__(s,key,dtype): s.key=key; s.dtype=dtype
def rebuild(storage,offset,size,stride,*a):
    buf=np.frombuffer(z.read(f"{root}/data/{storage.key}"),dtype=storage.dtype)
    n=int(np.prod(size)) if size else 1
    arr=np.lib.stride_tricks.as_strided(buf[offset:],shape=size,strides=[s*buf.itemsize for s in stride]) if size else buf[offset:offset+1]
    return np.array(arr)
class U(pickle.Unpickler):
    def find_class(s,mod,name):
        if name=="_rebuild_tensor_v2": return rebuild
        if name=="FloatStorage": return np.float32
        if mod=="collections" and name=="OrderedDict":
            import collections; return collections.OrderedDict
        if name=="_rebuild_parameter": return lambda d,*a: d
        return super().find_class(mod,name)
    def persistent_load(s,pid):
        _,st,key,loc,numel=pid
        dt=np.float32 if (st is np.float32 or getattr(st,'__name__','')=="FloatStorage" or 'Float' in str(st)) else np.float32
        return Stor(key,dt)
sd=U(z.open(f"{root}/data.pkl")).load()
if "params" in sd: sd=sd["params"]
keys=list(sd.keys()); print(len(keys),keys[:4],keys[-3:])
nodes=[];inits=[]
def add(n,a): inits.append(numpy_helper.from_array(a.astype(np.float32),n))
x="input"; i=0; li=0
body=sorted({int(k.split('.')[1]) for k in keys})
for idx in body:
    w=sd.get(f"body.{idx}.weight")
    if w is not None and w.ndim==4:
        add(f"w{idx}",w); add(f"b{idx}",sd[f"body.{idx}.bias"])
        nodes.append(helper.make_node("Conv",[x,f"w{idx}",f"b{idx}"],[f"c{idx}"],pads=[1,1,1,1])); x=f"c{idx}"
    elif w is not None:
        add(f"p{idx}",w.reshape(-1,1,1))
        nodes.append(helper.make_node("PRelu",[x,f"p{idx}"],[f"r{idx}"])); x=f"r{idx}"
nodes.append(helper.make_node("DepthToSpace",[x],["ds"],blocksize=4,mode="CRD"))
add("scales",np.array([1,1,4,4],np.float32))
nodes.append(helper.make_node("Resize",["input","","scales"],["up"],mode="nearest"))
nodes.append(helper.make_node("Add",["ds","up"],["output"]))
g=helper.make_graph(nodes,"esr",[helper.make_tensor_value_info("input",TensorProto.FLOAT,[1,3,None,None])],
  [helper.make_tensor_value_info("output",TensorProto.FLOAT,[1,3,None,None])],inits)
m=helper.make_model(g,opset_imports=[helper.make_opsetid("",13)]); m.ir_version=8
onnx.save(m,"sr/esr.onnx"); print("saved")
