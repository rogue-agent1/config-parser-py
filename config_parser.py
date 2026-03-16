#!/usr/bin/env python3
"""Hierarchical config with env vars, defaults, and validation."""
import os, sys, json, re

class Config:
    def __init__(self,defaults=None): self.data=defaults or {}; self.validators={}
    def set(self,key,value):
        parts=key.split("."); d=self.data
        for p in parts[:-1]: d=d.setdefault(p,{})
        d[parts[-1]]=value
    def get(self,key,default=None):
        parts=key.split("."); d=self.data
        for p in parts:
            if isinstance(d,dict) and p in d: d=d[p]
            else: return default
        return d
    def from_env(self,prefix="APP"):
        for k,v in os.environ.items():
            if k.startswith(prefix+"_"):
                key=k[len(prefix)+1:].lower().replace("__",".")
                self.set(key,v)
    def merge(self,other):
        def _merge(a,b):
            for k,v in b.items():
                if k in a and isinstance(a[k],dict) and isinstance(v,dict): _merge(a[k],v)
                else: a[k]=v
        _merge(self.data,other)
    def validate(self,key,fn): self.validators[key]=fn
    def check(self):
        errors=[]
        for key,fn in self.validators.items():
            val=self.get(key)
            if not fn(val): errors.append(f"{key}: invalid ({val})")
        return errors
    def to_json(self): return json.dumps(self.data,indent=2)

if __name__ == "__main__":
    cfg=Config({"server":{"host":"localhost","port":8080},"db":{"url":"sqlite:///app.db"}})
    cfg.merge({"server":{"port":9090},"debug":True})
    cfg.set("server.workers",4)
    cfg.validate("server.port",lambda v:isinstance(v,int) and 1<=v<=65535)
    cfg.validate("server.host",lambda v:isinstance(v,str) and len(v)>0)
    errors=cfg.check()
    print(f"Port: {cfg.get('server.port')}")
    print(f"Workers: {cfg.get('server.workers')}")
    print(f"Errors: {errors}")
    print(cfg.to_json())
