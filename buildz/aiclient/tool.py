
from buildz import pyz, xf, fz, path as pathz, dz, log as logz
from os.path import join, dirname, isfile
from os import listdir
import sys
dp = dirname(__file__)
tl_dp = join(dp, "skills")
'''
tools/dp/conf.js:
[
    {
        @fc: ...
        @folder: 
        @depends: [...]
        @depend_skills: [...]
        name: ...
        ...
    }
]
'''
class NoSkillFound(Exception):
    def __init__(self, name, src=None):
        req = ""
        if src is not None:
            req = f"required by skill '{src}' "
        msg = f"skill '{name}' {req}not found in local"
        super().__init__(msg)
class ToolsManager:
    def __init__(self, dp=tl_dp, log=None):
        dp = dp or tl_dp
        log = log or logz.simple()
        self.dp = dp
        self.pth = pathz.Path(dp)
        self.tools = {}
        self.caches = {}
        self.log = log
    def format(self, conf):
        rst = {}
        for k, v in conf.items():
            if k.find("@")==0:
                continue
            if k == 'des' or k == 'desc':
                k = 'description'
            if k =='inputs' or k == 'input':
                k = 'parameters'
            if k == 'req' or k == 'reqs':
                k = 'required'
            rst[k] = v
        rst = dz.maps(type="function", function=rst)
        return rst
    def add(self, conf, dp):
        site = conf.get("@folder", "../..")
        dp = self.pth(dp, site)
        fc = conf.get("@fc")
        dep_skills = conf.get("@depend_skills")
        deps = conf.get("@depends")
        name = conf.get("name")
        assert name is not None
        assert fc is not None
        self.tools[name] = dz.maps(name=name, fc =fc, dp = dp, dep_skills=dep_skills, deps=deps, conf=self.format(conf))
    def scan(self):
        log = self.log("scan")
        dps = listdir(self.dp)
        self.tools = {}
        for dp in dps:
            fp = self.pth(dp, "conf.js")
            scfp = self.pth(dp, "conf.py")
            log.debug(f"scan {dp}: {fp} or {scfp}")
            if isfile(fp):
                log.debug("json exists")
                confs = xf.loadf(fp)
            elif isfile(scfp):
                log.debug("py exists")
                conf_obj = pyz.load("buildz.aiclient.skills."+dp+".conf")
                if not hasattr(conf_obj, "all"):
                    continue
                confs = conf_obj.all
                if callable(confs):
                    confs = confs()
            else:
                log.debug("not conf.* exists")
                continue
            if type(confs)==dict:
                confs = [confs]
            for conf in confs:
                self.add(conf,  dp)
    def out(self):
        tools = [it['conf'] for it in self.tools.values()]
        return tools
    def cache(self, name, src=None, refresh=False):
        if name in self.caches and not refresh:
            return self.caches[name]
        if name not in self.tools:
            raise NoSkillFound(name, src)
        fc, dp, dep_skills, deps = dz.g(self.tools[name], fc=None, dp=None, dep_skills=None, deps=None)
        assert fc is not None, f'unexcept fc is None for skill {name}'
        if deps is not None and len(deps)>0:
            self.log.warn(f"[WARN] deps not impl yet")
        if dep_skills is not None and len(dep_skills)>0:
            for dep in dep_skills:
                self.cache(dep, src or dep, refresh)
        if dp is not None and dp not in sys.path:
            sys.path.append(dp)
        if type(fc)==str:
            fc = pyz.load(fc)
        self.caches[name] = fc
        return fc
    def call(self, name, args):
        try:
            fc = self.cache(name)
        except NoSkillFound as exp:
            return str(exp)
        try:
            rst = fc(**args)
            if rst is None:
                rst = "执行成功"
            return str(rst)
        except Exception as exp:
            return f"exception in running skill '{name}': {exp}"

pass


