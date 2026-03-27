
from typing import Union, get_type_hints
import inspect
from buildz import dz, log as logz
__doc__="""
package will be focus on buildz.aiclient.skills.{skill_folder}
example:
    skill_folder is demo
    will import like 'from buildz.aiclient.skills.demo import conf'
"""
def types():
    rst = {}
    rst[int] = "integer"
    rst[str]="string"
    rst[float]="float"
    rst[list] = "array"
    rst[object] = "object"
    return rst
class Note:
    def all(self):
        rst = list(self.conf.values())
        return rst
    def add_type(self, type, name):
        self.types[type] = name
    def __init__(self, log=None):
        self.conf = {}
        self.types = types()
        self.default_type = object
        log = log or logz.simple()
        self.log = log("note")
    def analyze_vars(self, fc):
        param_names = fc.__code__.co_varnames[:fc.__code__.co_argcount]
        type_hints = get_type_hints(fc)
        defaults = fc.__defaults__ or ()
        num_defaults = len(defaults)
        num_params = len(param_names)
        default_values = {}
        for i, name in enumerate(param_names):
            if i >= num_params - num_defaults:
                default_values[name] = defaults[i - (num_params - num_defaults)]
        inputs = {}
        reqs = []
        for key in param_names:
            inputs[key]= {}
            tp = type_hints[key] if key in type_hints else self.default_type
            if tp not in self.types:
                tp = self.default_type
            if key not in default_values:
                reqs.append(key)
            inputs[key]['type']=self.types[tp]
        out = {}
        dz.s(out, type="object", properties=inputs, reqs =reqs)
        return out
    def get(self, fc):
        #self.log.debug(f"get: {fc}")
        idx = id(fc)
        if idx not in self.conf:
            self.conf[idx] = {}
            self.conf[idx]['@fc']=fc
            self.conf[idx]['inputs'] = self.analyze_vars(fc)
        conf = self.conf[idx]
        #self.log.debug(f"get: {conf}")
        return conf
    def var(self, name, **maps):
        def wrap(fc):
            conf = self.get(fc)
            inputs = conf['inputs']['properties']
            inputs[name].update(maps)
            return fc
        return wrap
    def skill(self, name, des = None, **maps):
        #self.log.debug(f"skill {name}")
        def wrap(fc):
            conf = self.get(fc)
            conf['name'] = name
            if des:
                conf['des']=des
            conf.update(maps)
            return fc
        return wrap
    def var_des(self, **maps):
        def wrap(fc):
            conf = self.get(fc)
            inputs = conf['inputs']['properties']
            for k,v in maps.items():
                inputs[k]['des'] = v
            return fc
        return wrap
