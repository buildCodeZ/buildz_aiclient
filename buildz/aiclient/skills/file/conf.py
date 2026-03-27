
from buildz.aiclient import note
from buildz import fz
import os
ac = note.Note()
@ac.skill("file.read", "读取文本文件内容")
@ac.var("fp", des="文件路径")
@ac.var("coding", des="文件编码格式，默认utf-8")
def read(fp:str, coding:str="utf-8"):
    return fz.read(fp).decode(coding)

pass

@ac.skill("file.write", "往文件里写入文本数据，文件存在则替换，文件不存在则新建")
@ac.var_des(
    s="文本数据内容",
    fp="文件路径",
    coding="文件编码格式，默认utf-8"
)
def write(s: str, fp:str, coding:str="utf-8"):
    fz.makefdir(fp)
    fz.write(s.encode(coding), fp)

@ac.skill("file.list", "遍历路径下的文件/文件夹，返回文件/文件夹列表")
@ac.var_des(
    path="要遍历的路径"
)
def list(path:str):
    return os.listdir(path)

pass

@ac.skill("file.mkdir", "创建文件夹，文件夹的前置路径不存在也会创建")
@ac.var_des(
    path="文件夹路径"
)
def mkdir(path:str):
    fz.makedir(path)

@ac.skill("file.remove", "删除文件/文件夹，如果文件夹下有其他文件/文件夹，会一起被删除")
@ac.var_des(
    path="文件/文件夹路径"
)
def remove(path):
    fz.removes(path)

all=ac.all()
