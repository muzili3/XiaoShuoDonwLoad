#下载久久小说网全部小说，并分门别类下载   网址:https://www.jjxsw.la/
import os
import requests
from bs4 import BeautifulSoup
import re
import random
import time

theme_dict = {}
header = {"User-Agent":"Chrome/45"}


def wangzhi(path):
    '''获得输入网址内所有title属性和href属性及，并返回字典对'''
    href_dict = {}
    try:
        r = requests.get(path,headers = header,timeout = 10)
    except requests.exceptions.ReadTimeout as e:
        return href_dict
    except requests.exceptions.ConnectionError as e:
        return href_dict
    if r.status_code == 200:
        
        sleep_time = random.randint(0,300)/100
        time.sleep(sleep_time)
        demo = r.text
        soup = BeautifulSoup(demo,'html.parser')
        for x in soup.body.descendants:
            if 'bs4.element.Tag' in str(type(x)):
                if 'href' in x.attrs.keys():
                    if 'title' in x.attrs.keys():
                        href_dict[x.attrs['href']] = x.attrs['title']
                    else:
                        href_dict[x.attrs['href']] = None
        del r
    return href_dict

def theme(path):
    '''获得小说网站所有主题连接及其名字，并写入theme_dict'''
    wangzhi_dict = wangzhi(main_path)
    for x in wangzhi_dict.keys():
        if wangzhi_dict[x]:
            if x.startswith('/txt/') and 'htm' not in x:
                theme_dict[main_path + x] = wangzhi_dict[x]

def mkdir(theme_dict):
    '''创建主题目录'''
    for x in theme_dict.values():
        if not os.path.exists(x):
            os.mkdir(x)
    print('主题所有目录创建成功')

def novel_page(path,theme_name):
    '''获得主题网站的所有小说网页网址，并写到对应目录1.txt内'''
    wangzhi_dict = wangzhi(path)
    wangzhi_list_simple = []
    wangzhi_list_full = []
    for x in wangzhi_dict.keys():
        if x.startswith('/txt/') and 'index' in x:
            wangzhi_list_simple.append(main_path + x)
    last_page = wangzhi_list_simple[-1]
    num = re.findall('[0-9]+',last_page)[0]
    for x in range(1,int(num) + 1):
        wangzhi_list_full.append('{}'.join(last_page.split(num)).format(str(x)))
    xieru_txt = '\n'.join(wangzhi_list_full)
    xieru_path = theme_name + r'/主题网页地址.txt'
    page_write(xieru_txt,xieru_path)

def page_write(txt,name):
    '''按照相对路径name，写入txt文本，保存网页连接'''
    
    if os.path.exists(os.path.split(name)[0]):
        with open(name,'w') as f:
            f.write(txt)
        print('{}#目录#网页地址写入成功'.format(os.path.split(name)[0]))
    else:
        with open('error.txt','a') as f:
            f.write('{}#目录#不存在'.format(os.path.split(name)[0]))
        print('{}#目录#不存在'.format(os.path.split(name)[0]))

def novel_write(txt,name):
    '''按照相对路径name，写入txt文本，保存小说连接'''
    if os.path.exists(os.path.split(name)[0]):
        with open(name,'a') as f:
            f.write(txt)
        print('{}#目录#小说地址写入成功'.format(os.path.split(name)[0]))
    else:
        with open('error.txt','a') as f:
            f.write('{}#目录#不存在'.format(os.path.split(name)[0]))
        print('{}#目录#不存在'.format(os.path.split(name)[0]))


def theme_get(main_path):
    '''获得主网站下所有主题的链接及标题，并在工作目录下创建对应的目录'''
    theme(main_path)
    mkdir(theme_dict)

def page_download(theme_dict):
    '''获得并写入文件  主题网页地址.txt，各主题目录的所有网页链接'''
    for x in theme_dict.items():
        novel_page(x[0],x[1])

def novel_list_download(theme_dict):
    '''获得网页下小说链接，并写入到各主题目录下2.txt'''
    for x in theme_dict.values():
        with open(x + r'/主题网页地址.txt','r') as f:
            page_list = f.read().split('\n')
        a = 0   #计数
        for path in page_list:
            wangzhi_dict = wangzhi(path)
            novel_list = []
            xieru_txt = ''
            for y in wangzhi_dict.keys():
                if y.endswith('.htm'):
                    novel_list.append(main_path + y + '##' + wangzhi_dict[y])
            xieru_txt = '\n' + '\n'.join(novel_list[:10])     # 写10，限制每页的爬取数量为10，防止重复爬取
            xieru_path = x + r'/2.txt'
            novel_write(xieru_txt,xieru_path)
            a = a+1
            print('{}目录第{}页网页小说网址写入成功'.format(x,str(a)))

def download_novel_list_download(theme_dict):
    '''从小说连接获得小说下载连接，并写入到各主题目录下3.txt'''
    for x in theme_dict.values():
        download_and_title_list = []
        with open(x + r'/2.txt','r') as f:
            a = f.read()
        b = a.split('\n')
        num1 = 0
        for y in b:
            if y:
                path = y.split('##')[0]    #从本地获得小说链接
                name = y.split('##')[1]    #从本地获得小说名字
            
                wangzhi_dict = wangzhi(path)
                for z in wangzhi_dict.keys():
                    if 'dl' in z:
                        path1 = main_path + z
             
                try:
                    wangzhi_dict1 = wangzhi(path1)
                    for wz in wangzhi_dict1.keys():
                        if wz.endswith(':::') and 'pathid=1' in wz:
                            download_link = main_path + wz     #获得小说下载链接
                            download_and_title_list.append(download_link + '##' + name)
                            num1 = num1 + 1
                            print('{}目录已获得第 {} 条下载链接，书名:{}'.format(x,str(num1),name))
                except NameError as E:
                    print('produce error and pass')
        xieru_txt = '\n'.join(download_and_title_list)
        with open(x + r'/3.txt','w') as f:
            f.write(xieru_txt)
        print('{}目录小说下载链接写入成功'.format(x))

def download_xiaoshuo(theme_dict):
    '''获得本地小说链接，并将压缩文件开始下载到本地'''
    for x in theme_dict.values():
        try:
            with open(x + r'/3.txt','r') as f:
                a = f.read()
        except UnicodeDecodeError as e:
            with open(x + r'/3.txt','r',encoding = 'utf-8') as f:
                a = f.read()
        except FileNotFoundError as e:
            continue
        b = a.split('\n')
        total = len(b)
        num = 0
        for y in b:
            if y:
                download_link = y.split('##')[0]    #从本地获得小说链接
                name = y.split('##')[1]    #从本地获得小说名字
                if '/' in name:
                        name = name.replace('/','@')
                if os.path.exists(x + '//' + name + '.zip'):
                    num = num + 1
                    print('{} 目录下，已存在书名为 {} 的小说压缩包，跳过该小说的下载'.format(x,name))
                    continue
                try:
                    xieru_zip = requests.get(download_link,headers = header,timeout = 5)
                except requests.exceptions.ReadTimeout as e:
                    continue 
                except requests.exceptions.ConnectionError as e:
                    continue
                sleep_time1 = random.randint(0,300)/100
                time.sleep(sleep_time1)
                if xieru_zip.status_code == 200:
                    with open(x + '//' + name + '.zip','wb') as f:
                        f.write(xieru_zip.content)
                    num = num + 1
                    print('{} 目录 已下载{}本小说，将要下载第{}本小说，书名为：{}，还剩余 {} 本小说将要下载'.format(x,str(num),str(num + 1),name,str(total - num)))
            


if __name__ == '__main__':
    main_path = 'https://ww.jjxsw.la'
    theme_get(main_path)
    page_download(theme_dict)
    novel_list_download(theme_dict)
    download_novel_list_download(theme_dict)
    download_xiaoshuo(theme_dict)
    
