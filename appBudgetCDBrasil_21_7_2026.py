import os
import io
import re
import time
import segno
import httpx
import random
import locale
import base64
import psutil
import sqlite3
import pymupdf
import zipfile
import mammoth
import asyncio
import calendar
import edge_tts
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from xhtml2pdf import pisa
import pandas as pd
from gtts import gTTS
import streamlit as st
import zstandard as zstd
from pathlib import Path
from datetime import date
from pypdf import PdfReader, PdfWriter
from io import BytesIO
from datetime import datetime
from decimal import Decimal
from streamlit_float import *
from unidecode import unidecode
from validate_docbr import CPF, CNPJ
from brutils.currency import format_currency
from brutils import convert_real_to_text
from brutils.ibge.uf import convert_uf_to_name
from brutils import is_valid_cpf, format_cpf
from brutils import is_valid_cnpj, format_cnpj
from selenium import webdriver
from docx import Document
from docx.shared import Pt
from docx.shared import Inches, Cm
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.print_page_options import PrintOptions
from streamlit_extras.scroll_to_element import *
locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')

class dialogHelp():
    def __init__(self, title):
        self.title = title
        self.dictFields = {"creator": ["Sandro Rogério Alves e Silva"], 
                           "font": ["Câmara dos Deputados"], 
                           "link": ["https://dadosabertos.camara.leg.br/swagger/api.html?tab=staticfile"], 
                           "actual": ["diária, exceto aos sábados, domingos e feriados"]
        }
        self.valFields = [value[0] for value in list(self.dictFields.values())]
        self.aliasFields = ("desenvolvedor", "órgão supridor dos dados", "link dos dados oficiais", 
                            "atualização do aplicativo")
        self.dictLinks = {
              "url": [
                "https://www.camara.leg.br/cota-parlamentar/",
                "https://www2.camara.leg.br/comunicacao/assessoria-de-imprensa/guia-para-jornalistas/cota-parlamentar",
                "https://www.camara.leg.br/cota-parlamentar/2016_Glossario_para_o_CotasNet.pdf",
                "https://dadosabertos.camara.leg.br/swagger/api.html#staticfile", 
                "https://www.camara.leg.br/transparencia/gastos-parlamentares/"
              ], 
              "info": [
                "cota para exercício da atividade parlamentar dos Deputados Federais", 
                "detalhes sobre a Cota Parlamentar dos Deputados Federais", 
                "glossário para entendimento das informações da Cota Parlamentar dos Deputados Federais", 
                "dados abertos da Cota Parlamentar dos Deputados Federais Câmara dos Deputados", 
                "gastos dos Deputados Federais"
              ]
        }
        self.taskObjective = ["Dá noções gerais e específicas sobre o aplicativo.", 
                              "Exibe vídeos deste app abrangendo telas e funcionalidades.", 
                              "Apresenta áudios com informações sobre este aplicativo.", 
                              "Abre janela com os links da Câmara dos Deputados que contém informações sobre a Cota Parlamentar.", 
                              "Apaga todos os dados da consulta e volta ao topo do aplicativo.", 
                              "Desativa o aplicativo."] 
        funcKeys = list(dictButtons.keys())
        self.functButt = [f"{dictButtons[key][2]} {dictButtons[key][0]}" for key in funcKeys]
        self.funcObjective = ["""Exibe na tela os dados da pesquisa por data, estado e nome, usando os 
                             dados com a formatação original da base de dados da Câmara dos Deputados.
                             Oferece opção de baixar arquivos ZIP ou PDF.""", 
                             """Exibe na tela os dados da pesquisa por data, estado e nome, usando os 
                             dados com a formatação modificada dos campos marcados com asterisco.
                             Oferece opção de baixar arquivos ZIP ou PDF.""", 
                             """Exibe gráficos das despesas agregadas de cada parlamentar, sendo um no formato de barras verticais e outro no de pizza.""", 
                             """Exibe os dados originais com os campos incompletos, faltantes ou formatados erroneamente na origem.""", 
                             """Gera arquivo PDF contendo os lançamentos (gastos) de cada parlamentar acompanhados, quando for o caso , 
                             de imagem do respectivo comprovante. """, 
                             """Gera arquivo Word contendo os lançamentos (gastos) de cada parlamentar, acompanhados, quando for o caso, 
                             de imagem do respectivo comprovante."""]
        self.funcDict = {"botão": self.functButt, 
                         "funcionalidade": self.funcObjective}
        keysButt = list(dictButtFloat.keys()) 
        self.taskButt = [f"{dictButtFloat[key][2]} {dictButtFloat[key][0]}" for key in keysButt]
        self.taskDict = {"botão": self.taskButt, 
                         "funcionalidade": self.taskObjective}        
        self.detailsButt = [":material/folder_info: Download"]
        self.detailsObjective = ["""Informa diferentes dados sobre a consulta formulada, incluindo 
                                 link, nome do arquivo (json), data de criação, data de modificação
                                 e tamanho (em MB)."""]
        self.detailsDict = {"opção": self.detailsButt, 
                            "Detalhes": self.detailsObjective}
        self.titles = [":material/apps: Gerais", ":material/task: Barra de tarefas", 
                       ":material/person_search: Detalhes da consulta", 
                       ":material/engineering: Barra de operações"]
        self.configTable = """
            <style>
                [data-testid="stTable"] td {
                    text-align: justify !important;
                    white-space: normal !important;
                }
                [data-testid="stTable"] table {
                    width: 100%;
                    table-layout: fixed;
                }
                    [data-testid="stTable"] th:first-child,
                    [data-testid="stTable"] td:first-child {
                        width: 30% !important; 
                }
            </style>"""
        
    @st.dialog(title="Informações sobre o app", width="large", icon=":material/info:", on_dismiss="ignore") 
    def helpInfo(self):
        dfFields = pd.DataFrame(self.dictFields)
        st.markdown(self.titles[0], unsafe_allow_html=True, width="stretch", text_alignment="left")
        st.dataframe(dfFields, 
                     column_config={
                        "creator": st.column_config.TextColumn(f"🧑‍💻 {self.aliasFields[0]}", 
                            help="Informa o nome completo do criador e mantenedor do aplicativo."), 
                        "font": st.column_config.TextColumn(f"🏛️ {self.aliasFields[1]}", 
                            help="Informa o órgão que fornece a base de dados usada no aplicativo."), 
                        "link": st.column_config.LinkColumn(f"🔗 {self.aliasFields[2]}", 
                            help="Link oficial dos arquivos JSON usados no aplicativo."), 
                        "actual": st.column_config.TextColumn(f"🗓️ {self.aliasFields[3]}", 
                            help="Esclarece a periodicidade de atualização do aplicativo.")
                    }, 
                    hide_index=True
        )
        colTask, colDetails, colFunc = st.columns([18, 17, 17], width="stretch", gap="small", vertical_alignment="top") 
        colTask.markdown(self.titles[1], unsafe_allow_html=True, width="stretch", text_alignment="left")
        colTask.table(self.taskDict, width="content")
        colDetails.markdown(self.titles[2], unsafe_allow_html=True, width="stretch", text_alignment="left")
        dfDetails = pd.DataFrame(self.detailsDict)
        colDetails.table(dfDetails, width="content")
        colFunc.markdown(self.titles[3], unsafe_allow_html=True, width="stretch", text_alignment="left")
        st.markdown(self.configTable, unsafe_allow_html=True)        
        dfFunc = pd.DataFrame(self.funcDict)
        colFunc.table(dfFunc, width="content")
        
    @st.dialog(title="Vídeos", width="large", icon=":material/video_library:", on_dismiss="ignore")
    def helpVds(self):
        taskButtRedux = self.taskButt[:-1]
        allTabs = taskButtRedux + self.detailsButt + self.functButt
        tabsName = st.tabs(allTabs, width="stretch", default=None)
        dirVds = st.session_state[addKeys[2]]
        if dirVds == 'allDirs': 
            pathVds = Path(dirVds)
            vdsFiles = [f.name for f in pathVds.iterdir()]
        else:
            vdsFiles = [file for file in os.listdir(dirVds)]
        for t, tab in enumerate(tabsName): 
            with tab:
                nameTab = allTabs[t]
                st.markdown(f":red[**{nameTab}**]", unsafe_allow_html=True, text_alignment="center")
                nameTabRe = nameTab.split()[1].lower()
                nameTabFile = f"{nameTabRe}.webm"
                try:
                    pos = vdsFiles.index(nameTabFile)
                    if pos >= 0:
                        vdsFile = open(os.path.join(dirVds, vdsFiles[pos]), "rb")
                        vdsBytes = vdsFile.read()
                        with st.container(border=True):
                            st.video(vdsBytes, width="stretch")
                except: 
                    pass
                    
    @st.dialog(title="Áudios sobre o aplicativo", width="large", icon=":material/select_to_speak:", on_dismiss="ignore")
    def helpAuds(self):
        self.nSounds = len(st.session_state[addKeys[0]])
        colGeral, colTask, colDetails, colFunc = st.columns(4, vertical_alignment="top", width="stretch", 
                                                            border=False)
        self.colsImage(self.valFields, self.aliasFields, self.valFields, colGeral, 0)
        self.colsImage(self.taskButt, self.taskButt, self.taskObjective, colTask, 1)
        self.colsImage(self.detailsButt, self.detailsButt, self.detailsObjective, colDetails, 2)
        self.colsImage(self.functButt, self.functButt, self.funcObjective, colFunc, 3) 
        
    def streamFunc(self): 
        for word in self.field.split(" "):
            yield word + " "
            time.sleep(0.02)  
    
    def colsImage(self, *args):
        events = args[0]
        buttNames = args[1]
        buttObjective = args[2]
        colEvent = args[3] 
        pos = args[4]
        wEvents = len(events)
        fieldValsEvent = [f"{buttNames[w]} {buttObjective[w]}" for w in range(wEvents)] 
        fieldValsEventStr = [f":blue[**{buttNames[w]}**]" for w in range(wEvents)] 
        with colEvent: 
            st.markdown(self.titles[pos], unsafe_allow_html=True, width="stretch", text_alignment="left")
            for f, field in enumerate(fieldValsEvent):
                fieldStr = fieldValsEventStr[f]
                try: 
                    sounData = st.session_state[addKeys[0]][fieldStr]
                except: 
                    voice = random.choice(voicesOpts)
                    sounData = asyncio.run(operationFiles(None).createAudVoice(field, voice))
                    st.session_state[addKeys[0]][fieldStr] = sounData
                colText, colSound = st.columns([6, 5], vertical_alignment="center", width="stretch")
                self.field = fieldStr
                colText.write_stream(self.streamFunc)          
                colSound.audio(sounData, format="audio/mp3", width="stretch")
    
    @st.dialog(title="Links da _Câmara dos Deputados_ (Cota Parlamentar)", width="large", icon=":material/dataset_linked:", on_dismiss="ignore")
    def helpLinks(self):
        df = pd.DataFrame(self.dictLinks)
        st.dataframe(
            df,
            column_config={
                "url": st.column_config.LinkColumn("🌐 link para acesso", width=540, 
                    help="Links oficiais da Câmara dos Deputados para acesso a informações da Cota Parlamentar. "), 
                "info": st.column_config.TextColumn("📍 informações acessíveis", 
                    help="Discrimina o conteúdo acessível pelo usuário.")
            },
            hide_index=True
        )
        
    @st.dialog(title="Customização", width="medium", icon=":material/settings:", on_dismiss="ignore")
    def helpSetup(self):
        pass

class graphics(): 
    def __init__(self, data, typeExp, collorAll):
        self.data = data
        self.typeExp = typeExp
        self.collorAll = collorAll
        
    def graphChart(self): 
        cols = self.data.columns
        expense = self.data[cols[7]].tolist()
        value = self.data[cols[-1]].tolist()
        dictExpVal = {}
        symbs = [":material/bar_chart:", ":material/donut_small:"]
        for e, exp in enumerate(expense):
            name = exp
            val = value[e]
            if name.strip() == "":
                dictExpVal['VALOR TOTAL'] = value[-1] #só em alguns casos
            else:
                dictExpVal.setdefault(name, 0)
                dictExpVal[name] += val
        names = list(dictExpVal.keys())
        values = list(dictExpVal.values())
        coloRandom = [self.collorAll[name] for name in names]
        namesRedux, valuesRedux, coloRedux = (names[:-1], values[:-1], coloRandom[:-1])
        dataBar = {"Categoria": namesRedux, "Valor": valuesRedux, "Cor": coloRedux}
        dfBar = pd.DataFrame(dataBar)
        dfBar = dfBar.sort_values(by="Valor")
        (colBar,) = st.columns(1, vertical_alignment="top", width="stretch", gap="medium")
        w = 0
        legendFormat = dict(
                    orientation="v",  
                    yanchor="top",    
                    y=1,              
                    xanchor="left",   
                    x=1.02                  
        )
        with colBar:
            st.markdown(f"{symbs[w]} **Gráfico {w+1}**", text_alignment="center")
            fig = px.bar(dfBar, x="Categoria", y="Valor", color="Categoria")
            fig.update_xaxes(visible=False)
            fig.update_yaxes(title_text="")
            fig.update_layout(legend=legendFormat)
            fig.update_layout(legend_title_text='Categorias de gasto')
            fig.update_layout(legend=dict(traceorder="reversed"), 
                              separators=',.', 
                              margin=dict(t=40, b=10, l=10, r=10))
            fig.update_yaxes(tickprefix='R$ ', tickformat=',.2f')
            fig.update_traces(
                texttemplate='R$ %{y:,.2f}',
                textposition='outside',
                hovertemplate='<b>%{x}</b><br>Valor: R$ %{y:,.2f}<extra></extra>',
            )
            fig.update_yaxes(range=[0, dfBar['Valor'].max() * 1.15])            
            st.plotly_chart(fig, width="stretch", height="stretch")
        (colPie,) = st.columns(1, vertical_alignment="top", width="stretch", gap="medium")
        w += 1
        with colPie:
            st.markdown(f"{symbs[w]} **Gráfico {w+1}**", text_alignment="center")
            fig = px.pie(dfBar, values='Valor', names='Categoria', color="Cor") 
            mxValor = max(valuesRedux)
            pullVal = [0.32 if value == mxValor else 0.25 for value in values]  
            fig.update_traces(
                sort=True, 
                pull=pullVal, 
                textposition='inside',
                textinfo='percent+value',
                texttemplate='%{percent:.2%}<br>',
                hovertemplate=(
                    '<b>%{label}</b><br>Valor: R$ %{value:,.2f}<br>Porcentagem:'
                    ' %{percent:.2%}<extra></extra>'
                ),
            )
            fig.update_layout(separators=',.',                                
                              legend=legendFormat, 
                              legend_title_text='Categorias de gasto', 
                              margin=dict(t=40, b=10, l=10, r=10))
            st.plotly_chart(fig, width="stretch", height="content")

class acessories():
    def __init__(self, num):
        self.alphaNum = num
    
    def convertNumber(self, mode):
        if mode == 0:
            if self.alphaNum <= 999:
                num = self.alphaNum
            else:
                num = format_currency(self.alphaNum).replace('R$', '').split(',')[0]
        elif mode == 1:
            num = format_currency(self.alphaNum).replace('R$', '')
        else:
            num = format_currency(self.alphaNum)
            if num is None: 
                num = ""
        return num 
        
    def convertNumExt(self):
        value = Decimal(self.alphaNum)
        extensive = convert_real_to_text(value)
        return extensive
        
    def convertLegis(self): 
        dictLegis = {"53": ["01/02/2007", "31/01/2011"], "54": ["01/02/2011", "31/01/2015"], 
                     "55": ["01/02/2015", "31/01/2019"], "56": ["01/02/2019", "31/01/2023"], 
                     "57": ["01/02/2023", "31/01/2027"]}
        try:
            vaLegis = dictLegis[self.alphaNum.strip()]
            exprLegis = f"{self.alphaNum} ({vaLegis[0]} a {vaLegis[1]})"
            return exprLegis
        except:
            return self.alphaNum
    
    def convertState(self):
        if self.alphaNum.strip() == "":
           return self.alphaNum
        try:
            nameStr = convert_uf_to_name(self.alphaNum)
            nameState = f"{self.alphaNum} ({nameStr})" if nameStr is not None else self.alphaNum 
        except:
            nameState = self.alphaNum
        return nameState
        
    def convertDate(self, categ): 
        if self.alphaNum.strip() == "":
            return self.alphaNum
        if categ == 0:
            try:
                dateIso = self.alphaNum
                dateObj = datetime.fromisoformat(dateIso)
                dateFormat = dateObj.strftime("%d/%m/%Y, %Hh%Mmin%Ss") 
                dateFormat = f"{self.alphaNum} ({dateFormat})"
            except:
                dateFormat = self.alphaNum
            return dateFormat
        else:
            try:
                monthFormat = calendar.month_name[int(self.alphaNum)].lower()
                monthFormat = f"{self.alphaNum} ({monthFormat})"
            except:
                monthFormat = self.alphaNum
            return monthFormat            
    
    def checkPartyAcronym(self): 
        try: 
            partyAcronym = f"{self.alphaNum} ({dictPartyAcronym[self.alphaNum]})"
            return partyAcronym
        except: 
            return self.alphaNum 
    
    def checkTypeDoc(self): 
        dictTypeDoc = {'0': 'nota fiscal', '1': 'recibo ou outros', '2': 'documento emitido no exterior', 
                       '3': 'despesa no parlaSul', '4': 'nota fiscal eletrônica', '5': 'nota fiscal eletrônica'} 
        try: 
            partyAcronym = f"{self.alphaNum} ({dictTypeDoc[self.alphaNum]})"
            return partyAcronym
        except: 
            return self.alphaNum         
        
    def checkCnpjCpf(self): 
        cpf = CPF()
        cnpj = CNPJ()
        codeClean = re.sub(r'[^0-9]', '', self.alphaNum)
        nCode = len(codeClean)
        newCode = None
        if nCode != 0:
            if nCode == 14:
                newCode = cnpj.mask(codeClean)
            else:
                newCode = cpf.mask(codeClean)
        else:
            return codeClean
        if newCode is None:
            return self.alphaNum
        else: 
            return newCode
            
    def extractData(self):
        dataAllSplit = []
        nums = [str(num) for num in range(self.alphaNum[0], self.alphaNum[1]+1)]
        for data in dataSiteCd:
            dataSplit = data.split(seps[1])
            if len(dataSplit) == 1:
                dataAllSplit.append(dataSplit)
            else:
                for num in nums: 
                    if any([dataSplit[0].find(num) >= 0, dataSplit[0].find(num) >= 0]):
                        dataAllSplit.append(dataSplit)
        return dataAllSplit
    
    def createQrCode(self, numScale): 
        qrcode = segno.make(self.alphaNum)
        buf = io.BytesIO()
        qrcode.save(buf, kind="png", scale=numScale)
        byteIm = buf.getvalue()
        return byteIm
        
    def definePlace(self):
        symbs = ["🚀", "✋"]
        placeText = f"{symbs[0]} Executando rotinas do app.<br>{symbs[1]} Aguarde, por favor!" 
        return placeText
    
    def checkListError(self, dataDf, cols, icons): 
        self.listError = []
        numCode = [2, 4]
        self.cols = cols
        self.icons = icons
        self.dictCode = {0: ["CNPJ/CPF inexistente", "CNPJ válido", "CPF válido", "CNPJ/CPF inválido"], 
                         1: ["sem formatação", "formatação certa", "formatação errada"], 
                         2: ["não formatável"]}
        essents = [1, 3, 6, 7, 9, 10, 11, 12, 14, 15, 16, 17, 25, 26, 27, 29, 30, 32]
        for d, data in enumerate(dataDf):
            if d not in numCode:
                if d in essents: 
                    dataStr = f"{data}{self.icons[3][0]}"
                else: 
                    dataStr =  data
                if data.strip() == "": 
                    dataStr += self.icons[2][0] 
                else:
                    dataStr += self.icons[0][0]
                self.listError.append(dataStr)
            else:
                self.code = data
                exprData = self.checkCodeDf()
                self.listError.append(exprData)
        self.defineCombs()
        return(self.dfComb, self.dfSymb) 
    
    def defineCombs(self):
        self.dictComb = {}
        self.dictSymb = {}
        symbols = [w[0] for w in self.icons.values()]
        symbObr = symbols[-1] 
        symbNames = [w[1] for w in self.icons.values()]
        nameObr = symbNames[-1]
        for c, col in enumerate(self.cols): 
            valError = self.listError[c]
            self.dictComb.setdefault(col, [])
            self.dictComb[col].append(valError)
            strSymb = self.changeVal(symbols, valError, symbObr, "",)
            strName = self.changeVal(symbols, valError, nameObr, "+", symbNames)
            keyError = f" {strSymb} ({strName})"
            self.dictSymb.setdefault(keyError, [])
            self.dictSymb[keyError].append(col)
        keySymb = list(self.dictSymb.keys())
        valVal = lambda v: self.dictSymb[v]
        lenVal = lambda l: len(self.dictSymb[l])
        nameVal = lambda a: acessories(lenVal(a)).convertNumExt().split()[0].strip().lower()
        exprVal = lambda w: f"{lenVal(w)} ({nameVal(w)}) campo" if lenVal(w) == 1 else f"{lenVal(w)} ({nameVal(w)}) campos"
        newDictSymb = {key:f"{exprVal(key)}:" + ' │ '.join(valVal(key)) for key in keySymb}
        self.dfComb = pd.DataFrame(self.dictComb)
        self.dfSymb = pd.DataFrame(newDictSymb, index=[0])
    
    def changeVal(self, values, valueData, valueTwo, sign, valuesPlus=None):
        valueOne = ""
        for v, value in enumerate(values): 
            if valueData.find(value) >= 0:
                if sign == "":
                    valueOne += value
                else:
                    valueOne += valuesPlus[v] if valueOne.strip () == "" else f" {sign} {valuesPlus[v]}"
        if valueOne.find(valueTwo) >= 0: 
            valueOne = valueOne.replace(valueTwo, "").replace(sign, "").strip()
            valueOne = f"{valueTwo}{valueOne}" if sign == "" else f"{valueTwo} {sign} {valueOne}"
        return valueOne       
    
    def checkCodeDf(self):
        if self.code.strip() == "":
            isCode = self.dictCode[0][0]
            codeStr = self.dictCode[1][0]
            codeCorrect = self.dictCode[2][0]
            symbAdd = self.icons[2][0]
        else:
            codeRe = re.sub(r'[^a-zA-Z0-9]', '', self.code)
            testOne = is_valid_cnpj(codeRe)
            testTwo = is_valid_cpf(codeRe)
            st.write(f"código original {self.code} e código regex {codeRe}") 
            codeStr = self.dictCode[1][0]
            codeCorrect = self.dictCode[2][0]
            if testOne: 
                isCode = self.dictCode[0][1]                
            else:
                if testTwo:
                    isCode = self.dictCode[0][2]
                else:
                    isCode = self.dictCode[0][3]
                formatCnpj = format_cnpj(self.code)
                formatCpf = format_cpf(self.code)
                if any([self.code == formatCnpj, self.code == formatCpf]):  
                    codeStr = self.dictCode[1][1]
                else:
                    codeStr = self.dictCode[1][2]        
                formatCnpjNew = format_cnpj(codeRe)
                formatCpfNew = format_cpf(codeRe)
                st.write(formatCnpjNew)
                st.write(formatCpfNew)
                if formatCnpjNew is not None: 
                    codeCorrect = f"({formatCnpjNew})"                        
                else:
                    if formatCpfNew is not None:
                        codeCorrect = f"({formatCpfNew})"
                    #else:
                        #codeCorrect = self.dictCode[2][0]                   
        codesYes = self.dictCode[0][1:3] + self.dictCode[1][1:2]
        codesYesStr = " ".join(codesYes)
        words = ["inexistente", "inválido", "sem", "errada", "não"]
        valCodes = [isCode, codeStr, codeCorrect]
        st.write(valCodes)
        symbAdd = self.icons[0][0]
        for valCode in valCodes: 
            for word in words: 
                if valCode.find(word) >= 0: 
                    symbAdd = self.icons[1][0]
                    break
        if self.code.strip() == "":
            symbAdd = f"{self.icons[3][0]}{self.icons[2][0]}"
            exprData = f"{isCode}; {codeStr}; {codeCorrect} {symbAdd}"
        else:
            symbAdd = f"{self.icons[3][0]}{symbAdd}"
            exprData = f"{self.code}; {isCode}; {codeStr}; {codeCorrect} {symbAdd}"
        return exprData       
            
class displayQuery():
    def __init__(self, title):
        self.title = title 
        
    def setPage(self, mode):
        st.html("""
            <style>
                .blockScreen {
                    position: fixed;
                    top: 0;
                    left: 0;
                    width: 100vw;
                    height: 100vh;
                    background-color: rgba(0, 0, 0, 1); 
                    backdrop-filter: blur(10px);           
                    z-index: 99999;                        
                    display: flex;
                    flex-direction: column;
                    justify-content: center;
                    align-items: center;
                }
                .customSpinner {
                    width: 60px;
                    height: 60px;
                    border: 6px solid #f3f3f3;
                    border-top: 6px solid #FF4B4B; 
                    border-radius: 50%;
                    animation: spin 1s linear infinite;
                }
                .textLoaded {
                    color: white;
                    font-family: sans-serif;
                    font-size: 1.2rem;
                    margin-top: 15px;
                    font-weight: 500;
                }
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
            </style>
            """)
        if mode == 0:
            st.set_page_config(
                page_title='Cotas parlamentares/Câmara dos Deputados',
                page_icon=':material/image:',
                layout='wide', 
                initial_sidebar_state=None, 
                menu_items=None
            )  
    
    def setHtmlPlace(self, colSet):
        if colSet is None:
            self.placeholderBlock = st.empty()
        else:
            self.placeholderBlock = colSet.empty()
        self.placeholderBlock.html(f"""
                <div class="blockScreen">
                    <div class="customSpinner"></div>
                    <div class="textLoaded">{self.title}...</div>
                </div>
        """)
        return self.placeholderBlock
    
    def queryDf(self, cols, allSelDf, results, colData, start, end, categ, typeExp):
        nSelDf = len(allSelDf)
        numStr = f"{nSelDf} deputado federal" if nSelDf <= 1 else f"{nSelDf} deputados federais" 
        self.nSelDf = nSelDf
        self.colThreeOne = [16, 4, 4]
        self.colThreeTwo = self.colThreeOne
        self.colThreeOneAlt = [20, 4]
        self.colThreeTwoAlt = self.colThreeOneAlt
        self.colTwo = [4, 10]
        self.allSelDf, self.colData, self.start, self.end = (allSelDf, colData, start, end)
        self.cols, self.results = (cols, results)
        self.categ = categ
        self.typeExp = typeExp
        self.arrow = ":material/arrow_range:"        
        self.screenExpander()  
        self.screenLaunch()
    
    def screenExpander(self):
        dataAllSplit = acessories([self.start, self.end]).extractData()
        with self.colData.expander(label="Detalhes da consulta", expanded=False, icon=":material/person_search:", 
                                   width="stretch"):
            self.dataPies = dataAllSplit[1:]
            df = pd.DataFrame(self.dataPies)
            self.newCols = ['link para download', 'nome do arquivo', 'criação (dia e horário)', 'modificação (dia e horário)', 'tamanho']
            self.dictCols()
            df.columns = self.newCols
            nDf = len(df)
            if nDf == 1:
                exprDetail = "Arquivo-download utilizado e acesso ao site oficial"
            else:
                exprDetail = f"Informações sobre os {nDf} arquivos-download utilizados"
            st.markdown(f":material/folder_info: {exprDetail}", width="stretch")
            st.dataframe(data=df, 
                         column_config={
                                self.newCols[0]: st.column_config.LinkColumn(
                                    self.newCols[0],
                                    help="Clique para fazer download do arquivo."
                                )
                            }, hide_index=True) 
            st.space(size="small")
            try:
                colOrig, colQrOrig, colAudOrig = st.columns(self.colThreeOne, vertical_alignment="center", width="stretch", border=False)
                textAud = f"Para acessar o site oficial, dê um clique no link {linkOrig} ao lado ou no QRCODE, ou apenas leia o QRCODe." 
                voice = random.choice(voicesOpts)
                audData = asyncio.run(operationFiles(None).createAudVoice(textAud, voice)) 
                audExist = True
            except: 
                audExist = False
                colOrig, colQrOrig = st.columns(self.colThreeOneAlt, vertical_alignment="center", width="stretch", border=False)
            linkOrig = '.'.join(dataAllSplit[0])
            colOrig.markdown(f":material/link: {linkOrig}", unsafe_allow_html=True, 
                             width="stretch", text_alignment="left")
            byteImg = acessories(linkOrig).createQrCode(2)
            colQrOrig.image(byteImg, width="content", link=linkOrig)            
            if audExist: 
                colAudOrig.audio(audData, format="audio/mp3", width="stretch")
    
    def dictCols(self):
        self.dictTextAud = {}
        for n, newCol in enumerate(self.newCols): 
            self.dictTextAud.setdefault(newCol, [])
            for dataPie in self.dataPies:
                self.dictTextAud[newCol].append(dataPie[n])
        self.textAud = ''
        for dctText, aud in self.dictTextAud.items(): 
            audJoin = ' '.join(aud)
            self.textAud += f"{dctText} = {audJoin}"
    
    def screenLaunch(self):
        self.cont = 0
        nAllSelDf = len(self.allSelDf)
        self.allSummary = {}
        self.colsMonet = [2, 4, 3, 21, 23, 24, 30, 31, 32]
        self.colsDate = [5, 6, 14]
        self.colsParty = [25]
        self.colState = [26]
        self.colsTypeNum = [27]
        self.icons = {0: ["✅", "certo"], 1: ["❌", "errado"], 2: ["🚫", "vazio"], 
                      3: ["ℹ️", "essencial"]}
        self.placeText = acessories(None).definePlace()
        objDisplay = displayQuery("").setPage(1)
        self.allPdfBytes = {}
        colorAllRandom = {color: f"#{random.randint(0, 0xFFFFFF):06x}" for color in self.typeExp + ['VALOR TOTAL']}
        contG = 0
        for self.s, self.selDf in enumerate(self.allSelDf):
            self.allPdfBytes.setdefault(self.selDf, [])
            keyDf = f"{self.selDf}_{self.s + 1}"
            self.calcSumAll()
            self.summaryFull()
            self.addDf = [f"**Tabela com todos os gastos do(a) deputado(a) federal :red[{self.selDf}]**", 
                          f"**Detalhamento dos gastos do(a) deputado(a) federal :red[{self.selDf}]**", 
                          f"**Resumo dos gastos pesquisados**"] 
            if self.categ in [3]: 
                self.addDf[1] = f"**Detalhamento e análise dos gastos do(a) deputado(a) federal :red[{self.selDf}]**"
            with self.colData.container(border=True, width="stretch", horizontal_alignment="center", 
                                        vertical_alignment="center", key=keyDf): 
                st.subheader(self.addDf[0], icon=":material/list_alt:", width="stretch", text_alignment="center", anchor=None)
                with st.container(border=True):
                    (colDfAll, ) = st.columns(1, border=False) 
                    colDfAll.markdown(self.exprDf)
                    colAunch, colSum = st.columns(self.colTwo, border=False, width="stretch")
                    colAunch.markdown(self.exprLanc) 
                    colSum.markdown(self.exprLiq)
                    if self.categ in range(6):
                        if self.categ in [0, 2, 3]: 
                            st.dataframe(data=self.df, width="stretch", hide_index=True)
                        else:
                            self.dfOrig = self.df
                            self.configDataFrame()                            
                            st.dataframe(data=self.dfCopy, width="stretch", hide_index=True)
                if self.categ not in [2]:
                    for url in self.urlDocs:
                        st.subheader(self.addDf[1], icon=":material/box_edit:", width="stretch", text_alignment="center", anchor=None)
                        for u, ur in enumerate(url):
                            keyDfUrl = f"{self.selDf}_{self.s + 1}_{u+1}"
                            with st.container(border=True, key=keyDfUrl):
                                self.cont += u
                                (colDf, ) = st.columns(1, border=False)
                                colDf.markdown(self.exprDf)
                                contUs = f"{u+1}/{self.nLanc}"
                                colDetail, colLiq = st.columns(self.colTwo, border=False)
                                exprLanc = f"_lançamento_ :red[**{contUs}**]"
                                exprLancUr = f":material/tag: {exprLanc}"
                                valReal = self.newCotas[u][-1]
                                exprLiqUr = f":material/money_bag: _despesa líquida parcial de_ :red[**R$ {acessories(valReal).convertNumber(1)}**]"
                                exprLiqUr += f" (:blue[{(acessories(valReal).convertNumExt()).lower()}])"
                                colDetail.markdown(exprLancUr)
                                colLiq.markdown(exprLiqUr)
                                self.checkUrl(u, ur, contUs, exprLanc)
                else: 
                    contG += 1
                    keyGraphic = f"{keyDf}_{self.s + 1}_{contG}"
                    with st.container(border=True, key=keyGraphic):
                        exprGraphic = f"**Gráficos dos gastos do(a) deputado(a) federal :red[{self.selDf}]**"
                        st.subheader(exprGraphic, icon=":material/box_edit:", width="stretch", text_alignment="center", anchor=None)
                        graphics(self.df, self.typeExp, colorAllRandom).graphChart()
            self.colData.space(size="small")
        self.organizeDf()
        if self.categ in [4, 5]:
            bufferBio, allKeyData = operationFiles(None).createWord(self.allPdfBytes, self.categ)
            if self.categ == 4: 
                result = mammoth.convert_to_html(bufferBio)
                bufferBio.seek(0)
                html_content = result.value
                pdfBuffer = io.BytesIO()            
                pisa_status = pisa.CreatePDF(html_content, dest=pdfBuffer)
                pdfBuffer.seek(0)
                displayQuery('Criação de arquivo Word com imagens').downWordPdfImg(pdfBuffer, allKeyData, self.categ)
            else:        
                displayQuery('Criação de arquivo Word com imagens').downWordPdfImg(bufferBio, allKeyData, self.categ)
            
    def checkUrl(self, u, ur, contUs, exprLancUr):
        year, code, month, num, url = [ur[1], ur[2], ur[14], ur[16], ur[29]]
        if self.categ in [0, 3]:
            st.dataframe(data=self.df.iloc[[u]], width="stretch", hide_index=True)
        else:
            dfCopyUr = self.dfCopy.iloc[[u]]
            self.allPdfBytes[self.selDf].append(dfCopyUr)
            st.dataframe(data=dfCopyUr, width="stretch", hide_index=True)
        if self.categ in [0, 1, 4, 5]:
            pdfBytes = None
            urlExist = False
            colDown, colQrUrl, colAudOrig = st.columns(self.colThreeTwo, vertical_alignment="center", width="stretch", border=False)
            if url.strip() == '':
                pdfBytes = False
                st.markdown(f":material/ad_off: _link para download do comprovante de despesa não cadastrado._")
            else:
                addRec = "(:red[recomenda-se verificação usando as opções _link_ ou _qrcode_ abaixo])"
                try:
                    helpButt = "Caso não apareça documento algum, tente baixá-lo usando o link ou o qrCode abaixo. " \
                               "Caso apareça, posicione o mouse sobre a imagem, clicando com o botão direito para copiá-la ou salvá-la."
                    pdfBytes = asyncio.run(operationFiles(None).downPdfAsync(url))
                    if pdfBytes.startswith(b'%PDF-'):
                        urlExist = True
                        st.markdown(f":material/document_scanner: _documento baixado_", help=helpButt) 
                    else:
                        pdfBytes = operationFiles(None).seleniumImgPdf(url)
                        if pdfBytes != "":
                            urlExist = True
                            st.markdown(f":material/document_scanner: _documento baixado (ou imagem gerada)_", help=helpButt)
                        else: 
                            pdfBytes = operationFiles(None).seleniumRendPdf(url)
                            if pdfBytes != "":
                                urlExist = True
                                st.markdown(f":material/document_scanner: _documento baixado (ou imagem gerada)_", help=helpButt)
                    st.session_state[wordKeys[14]].setdefault(url, [])
                    comboUrl = (self.selDf, contUs.replace('/', '_'), month, year, code, num, self.df.iloc[[u]], pdfBytes) 
                    st.session_state[wordKeys[14]][url].append(comboUrl)
                    st.pdf(data=pdfBytes, height="stretch", key=f"pdf_{self.cont}")
                except Exception as e:
                    eAdd = f"_erro no download em virtude de inexistência do comprovante, erro no acesso à página oficial ou outra causa_ {addRec}"
                    st.markdown(f":material/document_scanner: _download não gerado_")
                    st.markdown(f":material/globe_2_cancel: {eAdd}", width="stretch")
                try:                
                    colDown, colQrUrl, colAudUrl = st.columns(self.colThreeTwo, vertical_alignment="center", width="stretch", border=False)      
                    textAud = f"Para tentar fazer download, dê um clique no link {url} ao lado ou no QRCODE, ou apenas leia o QRCODe." 
                    voice = random.choice(voicesOpts)
                    audData = asyncio.run(operationFiles(None).createAudVoice(textAud, voice)) 
                    audExist = True
                except: 
                    colDown, colQrUrl = st.columns(self.colThreeTwoAlt, vertical_alignment="center", width="stretch", border=False)      
                    audExist = False
                colDown.markdown(f":material/download_2: :red[**{url}**]", width="stretch")
                byteImg = acessories(url).createQrCode(2)
                colQrUrl.image(byteImg, width="content", link=url)
                if audExist: 
                    colAudUrl.audio(audData, format="audio/mp3", width="stretch")
            if self.categ in [4, 5]: 
                self.allPdfBytes[self.selDf].append(pdfBytes)
        elif self.categ == 3:
            iconStr = ' │ '.join([f"{w[0]} _{w[1]}_" for w in self.icons.values()])
            listError, listSymb = acessories(None).checkListError(ur, self.cols, self.icons)
            (colError, ) = st.columns(1, vertical_alignment="center", width="stretch", border=False)
            with colError:
                st.markdown(f":material/analytics: _mapeamento e análise dos dados referentes ao_ {exprLancUr} │ {iconStr}", width="stretch", text_alignment="left")
                st.dataframe(data=listError, width="content", hide_index=True)
                st.space(size="small")
                st.markdown(f":material/join_inner: _condensação dos dados relativos ao_ {exprLancUr}", width="stretch", text_alignment="left")
                st.dataframe(data=listSymb, width="content", hide_index=True)
              
    def organizeDf(self):
        keyDfAll = f"{self.cont}_all"
        with self.colData.container(border=True, width="stretch", horizontal_alignment="center", 
                                    vertical_alignment="center", key=keyDfAll): 
            st.subheader(self.addDf[-1], icon=":material/box_edit:", width="stretch", text_alignment="center", anchor=None)                   
            df = pd.DataFrame(self.allSummary)  
            keysSumm = list(self.allSummary.keys())
            for k, key in enumerate(keysSumm):
                match k: 
                    case 1: 
                        nDf = len(self.allSummary[key])
                    case 2:
                        qLanc = sum(self.allSummary[key])
                    case 3:
                        sumVal = sum(self.allSummary[key])
            colDetailAll, colLiqAll = st.columns(self.colTwo, border=False)
            self.addDf = "deputado(a) federal" if nDf <= 1 else "deputados(as) federais"
            exprLancUrAll = f":material/topic: :red[**{acessories(nDf).convertNumber(0)}**] _{self.addDf}_"
            exprLiqUrAll = f":material/money_bag: _despesa líquida global de_ :red[**R$ {acessories(sumVal).convertNumber(1)}**]"
            exprLiqUrAll += f" (:blue[{(acessories(sumVal).convertNumExt()).lower()}])"
            colDetailAll.markdown(exprLancUrAll)
            colLiqAll.markdown(exprLiqUrAll)
            self.dfCopy = self.df
            self.sumValues()
            self.seqNums = [2, 3]
            self.colsCopy = self.cols
            self.cols = self.colsSummary
            self.df = df
            self.sumValues()
            self.df[self.colsSummary[-1]] = self.df[self.colsSummary[-1]].apply(lambda val: f"{acessories(val).convertNumber(2)}")
            st.dataframe(data=self.df, width="stretch", hide_index=True)
            if self.categ in [0, 1]:
                displayQuery('Download de comprovantes').copyFile()
    
    def calcSumAll(self):
        cotas = [result for result in self.results if result[15] == self.selDf]
        self.newCotas = []
        nCotas = len(cotas)
        self.urlDocs = []
        for c, cota in enumerate(cotas):
            newCota = list(cota)
            newCota[0] = f"{acessories(c+1).convertNumber(0)}/{acessories(nCotas).convertNumber(0)}"
            self.newCotas.append(newCota)
            self.cont += 1
        self.cols[0] = "#"
        self.urlDocs.append(self.newCotas)
        allLiq = [cota[-1] for cota in self.newCotas]
        self.df = pd.DataFrame(self.newCotas, columns=self.cols)
        self.nLanc = nCotas
        self.sumLiq = []
        self.seqNums = [23, 24, 30, 31, 32]
        self.sumValues()
        
    def sumValues(self): 
        df = self.df
        self.dictNewLine = {self.cols[w]:[''] for w in range(len(self.cols))} 
        self.dictNewLine[self.cols[0]] = ['soma']  
        for w in self.seqNums:
            try:
                df[self.cols[w]] = df[self.cols[w]].astype(float)
            except:
                df[self.cols[w]] = df[self.cols[w]].fillna(0)
            try:
                totalSum = df[self.cols[w]].sum()
            except:
                totalSum = 0
            try:
                if int(totalSum) == 0:
                    totalSum = 0
            except:
                pass
            self.dictNewLine[self.cols[w]] = [totalSum]
            if w == self.seqNums[-1]:
                self.sumLiq.append(totalSum)
        newLine = pd.DataFrame(self.dictNewLine)
        self.df = pd.concat([df, newLine], ignore_index=True)
        
    def summaryFull(self):
        self.exprLanc = f":material/topic: :red[**{self.nLanc}**] _lançamento_" if self.nLanc <= 1 else f":material/topic: :red[**{acessories(self.nLanc).convertNumber(0)}**] _lançamentos_"
        self.exprDf = f":material/person_apron: _deputado(a) federal_ :red[**{self.selDf}**]"
        self.valReal = self.sumLiq[0]
        keysSummary = [("#", self.s+1), ("deputado(a) federal", self.selDf), 
                       ("lançamentos", self.nLanc), ("despesa líquida geral", self.valReal)]
        sumLanc = float(0)
        sumVal = float(0)
        self.colsSummary = []
        for k, key in enumerate(keysSummary):
            self.colsSummary.append(key[0])
            self.allSummary.setdefault(key[0], [])
            self.allSummary[key[0]].append(key[1])
        self.exprLiq = f":material/money_bag: _despesa líquida geral de_ :red[**R$ {acessories(self.valReal).convertNumber(1)}**]"
        self.exprLiq += f" (:blue[{(acessories(self.valReal).convertNumExt()).lower()}])"
        
    def configDataFrame(self):
        newCols = {}
        self.dfCopy = self.dfOrig.copy()
        for c, col in enumerate(self.cols):
            newCols.setdefault(col, '')
            if c in self.colsMonet:
                newCols[col] = f"*{col}"
                if c in self.colsMonet[:2]:
                    self.dfCopy[col] = self.dfCopy[col].apply(lambda val: f"{acessories(val).checkCnpjCpf()}")
                elif c == self.colsMonet[2]: 
                    self.dfCopy[col] = self.dfCopy[col].apply(lambda val: f"{acessories(val).convertLegis()}")
                else:
                    self.dfCopy[col] = self.dfCopy[col].apply(lambda val: f"{acessories(val).convertNumber(2)}")
            else:
                if c == self.colState[0]: 
                    newCols[col] = f"*{col}"
                    self.dfCopy[col] = self.dfCopy[col].apply(lambda val: f"{acessories(val).convertState()}")
                elif c in self.colsDate: 
                    newCols[col] = f"*{col}"
                    if c in self.colsDate[:2]: 
                        self.dfCopy[col] = self.dfCopy[col].apply(lambda val: f"{acessories(val).convertDate(0)}")
                    else: 
                        self.dfCopy[col] = self.dfCopy[col].apply(lambda val: f"{acessories(val).convertDate(1)}")
                elif c in self.colsParty: 
                    newCols[col] = f"*{col}"
                    self.dfCopy[col] = self.dfCopy[col].apply(lambda val: f"{acessories(val).checkPartyAcronym()}")                
                elif c in self.colsTypeNum: 
                    newCols[col] = f"*{col}"
                    self.dfCopy[col] = self.dfCopy[col].apply(lambda val: f"{acessories(val).checkTypeDoc()}")  
                else:
                    newCols[col] = col
        self.dfCopy.rename(columns=newCols, inplace=True) 
        
    @st.dialog(title='Colunas', width="medium", icon=":material/analytics:", on_dismiss="ignore")
    def filterDf(self, cols):
        colsMark = [w for w in range(len(cols))]
        df = pd.DataFrame({"Filtros": cols})
        evento = st.dataframe(df, key="tabela", on_select="rerun", 
                              selection_mode="multi-row", selection_default={"selection": {"rows":colsMark}})
        linhas_selecionadas = evento.selection.rows
        if linhas_selecionadas:
            for linha in linhas_selecionadas:
                df_filtrado = df.iloc[linha]
    
    @st.dialog(title='Resultado', width="medium", icon=":material/analytics:", on_dismiss="ignore") 
    def menSearch(self, *args):
        nNames = args[0]
        nResults = args[1]
        yearStart = args[2]
        monthStart = args[3]
        yearEnd = args[4]
        monthEnd = args[5]
        uf = args[6]
        months = list(calendar.month_name)[1:]
        indStart = months.index(monthStart) + 1
        indEnd = months.index(monthEnd) + 1
        try:
            nameState = convert_uf_to_name(uf)
        except:
            nameState = "não identificável"
        nums = [nNames, nResults]
        newNums = list(map(lambda num: acessories(num).convertNumber(0), nums))
        exprSearch = f":material/date_range: **período**: {monthStart} de {yearStart} ({indStart}/{yearStart}) a {monthEnd} de {yearEnd} ({indEnd}/{yearEnd})<br>"
        exprSearch += f":material/flag_2: **estado**: {uf} ({nameState})<br>"
        exprSearch += f":material/numbers: **deputados**: {newNums[0]}<br>"
        exprSearch += f":material/article: **registros**: {newNums[1]}<br>"        
        st.markdown(exprSearch, unsafe_allow_html=True)

    @st.dialog(title='Erro', width="small", icon=":material/error:", on_dismiss="ignore") 
    def mensApp(self, *args):
        text = args[0]
        st.markdown(text, unsafe_allow_html=True)
            
    @st.dialog(title='Erro', width="small", icon=":material/error:", dismissible=False) 
    def mensAppFail(self, *args):
        text = args[0]
        st.markdown(text, unsafe_allow_html=True)
        buttClose = st.button(label="Fechar", key="keyButton_close", icon=":material/disabled_by_default:")
        if buttClose:
            st.markdown("""<meta http-equiv="refresh" content="0; url='https://www.google.com'" />
                        """, unsafe_allow_html=True) 
      
    @st.dialog(title='Cópia para pasta _download_', width="medium", icon=":material/file_copy:", 
               on_dismiss="ignore") 
    def copyFile(_self):
        dctData = st.session_state[wordKeys[14]]
        nData = len(dctData)
        if nData == 0:
            st.markdown("Não há documentos para download.")
        else:
            dctPdfBytes = []
            filesByte = []
            for dct, data in dctData.items(): 
                values = data[0]
                valuesOrig = [re.sub(r"[^\w\s]", "", value) for value in values[:-2]]
                valuesName = "_".join(valuesOrig) + ".pdf"
                valueBytes = values[-1]
                filesByte.append(filesByte)
                dctPdfBytes.append({"df": values[0], "name": valuesName, "bytes": valueBytes})
            ziPdfs, textPdfs = operationFiles(None).saveDownPdf(dctPdfBytes)
            nFiles = len(dctData)
            mergePdfs = operationFiles(None).saveMergePdf() if nFiles > 1 else ""
            st.markdown(textPdfs, unsafe_allow_html=True)
            colDownZip = st.columns([1.5, 6, 1.5], vertical_alignment="center", width="stretch", border=False) 
            colDowZipMerge = st.columns([6, 6], vertical_alignment="center", width="stretch", border=False) 
            now = datetime.now()
            nowStr = now.strftime("%d_%m_%Y_%d_%H_%M_%S")
            nameZip = [f"cotas_cd_{nowStr}.zip", "Gravará em sua pasta donwloads o arquivo zipado abaixo."]
            nameMerge = [f"cotas_cd_{nowStr}.pdf", "Gravará em sua pasta donwloads o arquivo PDF único abaixo."]              
            if all([ziPdfs, mergePdfs]): 
                colDowZipMerge[0].download_button(
                        label=f":material/folder_zip: {nameZip[0]}",
                        data=ziPdfs,
                        file_name=nameZip[0],
                        mime="application/zip",
                        key="keyButton_zip", 
                        width="stretch", 
                        help=nameZip[1])
                colDowZipMerge[1].download_button(
                        label=f":material/folder_zip: {nameMerge[0]}",
                        file_name=nameMerge[0],
                        data=mergePdfs,
                        mime="application/pdf", 
                        key="keyButton_pdf", 
                        width="stretch", 
                        help=nameMerge[1])
            else:
                if ziPdfs:
                    colDownZip[1].download_button(
                            label=f":material/folder: {nameZip[0]}",
                            data=ziPdfs,
                            file_name=nameZip[0],
                            mime="application/zip",
                            key="keyButton_zip", 
                            width="stretch", 
                            help=nameZip[1])
    
    @st.dialog(title='Cópia para pasta _download_', width="medium", icon=":material/file_copy:", 
               on_dismiss="ignore") 
    def downWordPdfImg(_self, fileBuffer, allDataBytes, categ):
        now = datetime.now()
        nowStr = now.strftime("%d_%m_%Y_%d_%H_%M_%S")
        if categ == 5:
            nameFile = [f"cotas_cd_{nowStr}.docx", "Gravará em sua pasta donwloads o arquivo word abaixo."]
        else: 
            nameFile = [f"cotas_cd_{nowStr}.pdf", "Gravará em sua pasta donwloads o arquivo pdf abaixo."]
        keys = list(allDataBytes.keys())
        nKeys = len(keys) 
        summKeys = 0
        textCount = ''
        for key in keys: 
            dataKey = allDataBytes[key]
            summKeys +=  dataKey
            exprLanc = "lançamentos" if dataKey > 1 else "lançamento"
            exprDf = f":material/person_3: {acessories(dataKey).convertNumber(0)} {exprLanc} do(a) deputado(a) federal {key}<br>"
            textCount += exprDf
        if len(keys) > 1:
            exprLanc = "lançamentos" if summKeys > 1 else "lançamento"
            exprDf = f":material/functions: {acessories(summKeys).convertNumber(0)} {exprLanc} (total)<br>"
            textCount += exprDf
        st.markdown(textCount, unsafe_allow_html=True)
        colDownWord = st.columns([1.5, 6, 1.5], vertical_alignment="center", width="stretch", border=False) 
        if categ == 5:
            colDownWord[1].download_button(
                label=f":material/downloading: {nameFile[0]}",
                data=fileBuffer,
                file_name=nameFile[0],
                width="stretch", 
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", 
                help=nameFile[1],
            )
        else:
            colDownWord[1].download_button(
                label=f":material/downloading: {nameFile[0]}",
                data=fileBuffer,
                file_name=nameFile[0],
                width="stretch", 
                mime="application/pdf", 
                help=nameFile[1]
            )

class windowStream():
    def __init__(self, cols, filters, fileDb, tableDb):
        self.cols = cols
        self.filters = filters
        #self.filters[keys[1]] == descrição de despesas
        #st.write(self.filters)
        self.keys = sorted(list(filters.keys()))
        self.fileDb = fileDb
        self.tableDb = tableDb
        self.yearNow = date.today().year
        self.monthNow = date.today().month 
        self.optMonthsAll = list(calendar.month_name)[1:]
        
    def insertWidget(self):
        nSize = 4
        st.markdown (":material/payments: :green[**Gastos da Câmara Federal - cota parlamentar**]", help="Mostra os gastos de deputados federais com a cota parlamentar.", 
                     width="stretch", text_alignment="center")
        colStart, colEnd, colUf, colDf = st.columns([nSize*3, nSize*3, nSize*1.9, nSize**2], vertical_alignment="center", 
                                                     width="stretch")
        self.indMonths = [w + 1 for w in range(len(self.optMonthsAll))]
        optYears = self.filters[self.keys[0]] 
        self.optYears = optYears
        optYears.insert(0, '')
        self.optYearsEnd = []
        self.optMonthsEnd = []
        self.typeExp = self.filters[self.keys[1]]
        optPart = self.filters[self.keys[3]]
        optUfs = self.filters[self.keys[4]]
        nOptUfs = len(optUfs)
        optUfs.insert(0, '')
        self.optMonths = []
        self.helpPlace = helpPlace
        with colStart:
            dictVal = self.helpPlace[1]
            with st.container(border=True, width="stretch", horizontal_alignment="center", 
                              vertical_alignment="center"):
                strStart = self.formatLabel(dictVal[0], dictVal[3], dictVal[4], dictVal[1])
                st.markdown(strStart, unsafe_allow_html=True, text_alignment="left", 
                            anchors=True, help=dictVal[2])
                colYearStart, colMonthStart = st.columns([6, 8], vertical_alignment="center", width="stretch")
                self.yearStart = colYearStart.selectbox(label=dictVal[1], options=optYears, width="stretch", 
                                                        label_visibility="collapsed", key=wordKeys[dictVal[3]],
                                                        placeholder=dictVal[5], on_change=self.changeState, args=(1, ))
                if self.yearStart:
                   self.defineMonths(1)
                else:
                   self.clearFields(1)
                self.monthStart = colMonthStart.selectbox(label=dictVal[1], options=self.optMonths, width="stretch", 
                                                          label_visibility="collapsed", key=wordKeys[dictVal[4]], 
                                                          disabled=st.session_state[wordKeys[1]], placeholder=dictVal[6], 
                                                          on_change=self.changeState, args=(2, ))
                if self.monthStart:
                   self.defineMonths(2)
                else:
                   self.clearFields(2)
        with colEnd:
            dictVal = self.helpPlace[2]
            with st.container(border=True, width="stretch", horizontal_alignment="center", 
                              vertical_alignment="center"):
                strStart = self.formatLabel(dictVal[0], dictVal[3], dictVal[4], dictVal[1])
                st.markdown(strStart, unsafe_allow_html=True, text_alignment="left", 
                            anchors=True, help=dictVal[2])
                colYearEnd, colMonthEnd = st.columns([6, 8], vertical_alignment="center", width="stretch")
                self.yearEnd = colYearEnd.selectbox(label=dictVal[1], options=self.optYearsEnd, width="stretch", 
                                                    key=wordKeys[dictVal[3]], label_visibility="collapsed", 
                                                    disabled=st.session_state[wordKeys[2]], placeholder=dictVal[5], 
                                                    on_change=self.changeState, args=(3, ))
                if self.yearEnd:
                   self.defineMonths(3)
                else:
                   self.clearFields(3)
                self.monthEnd = colMonthEnd.selectbox(label=dictVal[1], options=self.optMonthsEnd, width="stretch", key=wordKeys[dictVal[4]],
                                                      label_visibility="collapsed", disabled=st.session_state[wordKeys[3]], 
                                                      placeholder=dictVal[6], on_change=self.changeState, args=(4, ))
                try:
                    if not self.monthEnd:
                        self.clearFields(4)
                except:
                    pass
        with colUf:
            dictVal = self.helpPlace[3]
            with st.container(border=True, width="stretch", horizontal_alignment="center", 
                              vertical_alignment="center"):
                strStart = self.formatLabel(dictVal[0], dictVal[3], dictVal[1])
                st.markdown(strStart, unsafe_allow_html=True, text_alignment="left", 
                            anchors=True, help=f"{dictVal[2]} ({nOptUfs} existentes.)")
                if all([self.yearStart, self.monthStart, self.yearEnd, self.monthEnd]):
                    st.session_state[wordKeys[4]] = False
                else:
                    st.session_state[wordKeys[4]] = True
                uf = st.selectbox(label=dictVal[1], options=optUfs, width="stretch", label_visibility="collapsed", 
                             key=wordKeys[dictVal[3]], placeholder=dictVal[4], disabled=st.session_state[wordKeys[4]], 
                             on_change=self.changeState, args=(5, ))
                results = []
                optsName = []
                try:
                    if not uf:
                        self.clearFields(5)
                    else:
                        try:
                            if all([uf is not None, uf.strip() != '']):
                                objOperat = operationFiles(self.tableDb)
                                indStart = self.optMonthsAll.index(self.monthStart) 
                                indEnd = self.optMonths.index(self.monthEnd)
                                optsName, results = objOperat.searchFields(self.fileDb, self.cols, indStart, self.yearStart, indEnd, self.yearEnd, uf, self.indMonths)
                                if st.session_state[wordKeys[11]] == 0:
                                    objDisplay = displayQuery('Resultado da pesquisa')
                                    objDisplay.menSearch(len(optsName), len(results), self.yearStart, self.monthStart, self.yearEnd, self.monthEnd, uf)
                                st.session_state[wordKeys[11]] += 1
                        except:
                            pass
                except:
                    pass
                self.results = results
                nResults = len(results)
                self.nResults = nResults
                if nResults >= 1: 
                    dictVal = self.helpPlace[4] 
                    resultDisab = False
                else:
                    dictVal = self.helpPlace[5]
                    resultDisab = True 
                nNames = len(optsName)
                encText = ""
                if nNames == 1:
                    encText = f" (somente {nNames} encontrado)."
                elif nNames > 1:
                    encText = f" ({nNames} encontrados)."
                dictHelp =  dictVal[2] + encText
        with colDf:
            with st.container(border=True, width="stretch", horizontal_alignment="center", 
                              vertical_alignment="center"):
                strStart = self.formatLabel(dictVal[0], dictVal[3], dictVal[1])
                st.markdown(strStart, unsafe_allow_html=True, text_alignment="left", 
                            anchors=True, help=dictHelp)
                self.allSelDf = st.multiselect(label=dictVal[1], options=optsName, width="stretch", label_visibility="collapsed", 
                                               key=wordKeys[dictVal[3]], placeholder=dictVal[4], 
                                               accept_new_options=True, disabled=resultDisab)
        keyButtons = list(dictButtons.keys())
        nKeys = len(keyButtons)
        nSelfDf = len(self.allSelDf)
        if nSelfDf > 0:
            with st.container(border=True, width="stretch", horizontal_alignment="center", 
                         vertical_alignment="center"):
                colButtons = st.columns(nKeys)
                for c, col in enumerate(colButtons):
                    elemButton = dictButtons[keyButtons[c]]
                    col.button(label=elemButton[0], key=elemButton[1], on_click=self.checkButton, args=(c, ),  
                               use_container_width=True, width="stretch", icon=elemButton[2], help=elemButton[3])
        self.colData = st.columns(1)[0]
        self.fixedBar()
        
    def fixedBar(self):
        barFloat = self.colData.container()
        self.keyButtFloat = list(dictButtFloat.keys())
        nKeys = len(self.keyButtFloat)
        with barFloat:
            colButtons = st.columns(nKeys)
            for c, col in enumerate(colButtons):
                elemButton = dictButtFloat[self.keyButtFloat[c]]
                col.button(label=elemButton[0], key=elemButton[1], on_click=self.checkButtFloat, args=(c, ),  
                           use_container_width=True, width="stretch", icon=elemButton[2], help=elemButton[3])
            barFloat.float(
                       "position: fixed; bottom: 17px; left: 5%; height: 60px; width: 90%; background-color: #E6E4F5; padding: 10px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.3); z-index: 100;"
            )
    
    def checkButtFloat(self, item):
        match item:
            case 0:
                dialogHelp(self.keyButtFloat[item]).helpInfo()
            case 1:
                dialogHelp(self.keyButtFloat[item]).helpVds()
            case 2: 
                dialogHelp(self.keyButtFloat[item]).helpAuds()
            case 3: 
                dialogHelp(self.keyButtFloat[item]).helpLinks()
            case 4:
                dictVal = helpPlace[1]
                scroll_to_element(wordKeys[dictVal[3]])
                st.session_state[wordKeys[5]] = None
            case _:
                st.markdown("""<meta http-equiv="refresh" content="0; url='https://www.google.com/'" />
                            """, unsafe_allow_html=True)
    
    def checkButton(self, value):
        placeText = acessories(None).definePlace()
        objDisplay = displayQuery(placeText)
        placeHolder = objDisplay.setHtmlPlace(self.colData)
        title = f":material/data_table: acesso ao site oficial"
        objDisplay = displayQuery(title)
        objDisplay.queryDf(self.cols, self.allSelDf, self.results, self.colData, 
                           self.yearStart, self.yearEnd, value, self.typeExp)
        placeHolder.empty()
    
    def defineMonths(self, num):
        yearSel = self.yearStart
        self.optMonths = list(calendar.month_name)[1:]
        if yearSel == self.yearNow:
            self.optMonths = self.optMonths[:self.monthNow]
        self.optMonths.insert(0, '')
        match num:
            case 1:
                st.session_state[wordKeys[num]] = False   
                indYearSel = self.optYears.index(yearSel)
                self.optYearsEnd = [self.optYears[w] for w in range(len(self.optYears)) if w >= indYearSel]
                self.optYearsEnd.insert(0, '')  
            case 2:
                monthSel = self.monthStart
                st.session_state[wordKeys[num]] = False
                st.session_state[wordKeys[num+1]] = False
            case 3:
                monthSel = self.monthStart
                st.session_state[wordKeys[num]] = False
                indMonthSel = self.optMonths.index(monthSel)
                if self.yearStart == self.yearEnd:
                    self.optMonthsEnd = [self.optMonths[w] for w in range(len(self.optMonths)) if w >= indMonthSel]
                else:
                    self.optMonthsEnd = self.optMonthsAll
                self.optMonthsEnd.insert(0, '')
    
    def clearFields(self, opt):
        match opt:
            case 1:
               st.session_state[wordKeys[1]] = True
               st.session_state[wordKeys[2]] = True
               st.session_state[wordKeys[3]] = True
               st.session_state[wordKeys[9]] = ''
               st.session_state[wordKeys[10]] = [] 
            case 2:
               st.session_state[wordKeys[2]] = True
               st.session_state[wordKeys[3]] = True
               st.session_state[wordKeys[7]] = ''
               st.session_state[wordKeys[8]] = ''
               st.session_state[wordKeys[9]] = ''
               st.session_state[wordKeys[10]] = []                 
            case 3:
               st.session_state[wordKeys[3]] = True
               st.session_state[wordKeys[9]] = ''
               st.session_state[wordKeys[10]] = [] 
            case 4:
               st.session_state[wordKeys[9]] = ''
               st.session_state[wordKeys[10]] = []
            case 5:
                st.session_state[wordKeys[9]] = ''
                st.session_state[wordKeys[10]]= []
                st.session_state[wordKeys[11]] = 0
                
    def changeState(self, opt):
        if opt not in [5]:
            self.clearFields(opt) 
        else:
            st.session_state[wordKeys[10]]= []
            st.session_state[wordKeys[11]] = 0
    
    def formatLabel(self, *args):
        try:
            symbol = args[0]
            numOne = args[1]
            numTwo = args[2]
            exprMark = args[3]
            condTest = st.session_state[wordKeys[numOne]] and st.session_state[wordKeys[numTwo]]
        except:
            symbol = args[0]
            numOne = args[1]
            exprMark = args[2]
            condTest = st.session_state[wordKeys[numOne]]
        if condTest:
            strStart = f":red[{symbol} **{exprMark}** :material/check:]"
        else:
            strStart = f":gray[{symbol} {exprMark} :material/close:]"
        return strStart        
    
class operationFiles():
    def __init__(self, tableDb):    
        self.tableDb = tableDb
    
    @st.cache_data(show_spinner=False)    
    def mergeFilesZsdt(_self, dirDbZsdt, fileDbZsdt):
        filesZsdt = sorted([f for f in os.listdir(dirDbZsdt) if f.lower().find('fake') < 0])
        if not filesZsdt:
            return False
        nTasks = len(filesZsdt)
        with open(fileDbZsdt, "wb") as fOut:
            for n in range(nTasks):
                file = filesZsdt[n]
                pathOut = os.path.join(dirDbZsdt, file)
                with open(pathOut, "rb") as f_chunk:
                    fOut.write(f_chunk.read())
        return True
    
    @st.cache_data(show_spinner=False)
    def readFileSqlZsdt(_self, fileDbZsdt, fileDb):
        dctx = zstd.ZstdDecompressor()
        with open(fileDbZsdt, "rb") as compressFile:
            with dctx.stream_reader(compressFile) as reader:
                decompressData = reader.read()
        dbStream = io.BytesIO(decompressData)
        with open(fileDb, 'wb') as f:
            f.write(dbStream.getvalue())
        return fileDb
    
    @st.cache_data(show_spinner=False)
    def columnSql(_self, fileDb):
        connDisk = sqlite3.connect(fileDb)
        cursor = connDisk.cursor()
        cursor.execute(f"PRAGMA table_info({_self.tableDb})")
        colunas = [info[1] for info in cursor.fetchall()]
        connDisk.close()
        return colunas
        
    @st.cache_data(show_spinner=False)
    def distinctFields(_self, fileDb, allFieldsDb):
        zFieldsDb = len(allFieldsDb)
        dictFilters = {}
        connDisk = sqlite3.connect(fileDb)
        cursor = connDisk.cursor()
        fieldsDb = [allFieldsDb[z] for z in range(zFieldsDb) if z in [1, 7, 14, 25, 26]]
        for fielDb in fieldsDb: 
            query = f"SELECT DISTINCT {fielDb} FROM {_self.tableDb} ORDER BY {fielDb} ASC"
            df = pd.read_sql(query, connDisk)
            try:
                data = sorted([int(field) for field in df[fielDb].tolist()])
            except:
                data = sorted(df[fielDb].tolist())
            dictFilters[fielDb] = data
        connDisk.close()
        return dictFilters
    
    @st.cache_data(show_spinner=False)
    def searchFields(_self, fileDb, cols, indStart, yearStart, indEnd, yearEnd, uf, indMonths):
        monthsDict = {}
        allMonthStart = indMonths[indStart:]
        monthsDict[yearStart] = allMonthStart
        allMonthEnd = indMonths[:indEnd]
        monthsDict[yearEnd] = allMonthEnd
        noYears = [year for year in list(range(yearStart, yearEnd)) if year != yearStart and year != yearEnd] 
        for year in noYears: 
            monthsDict[year] = indMonths
        yearKeys = sorted(list(monthsDict.keys()))
        names = cols[15]
        dates = cols[6]
        year = cols[1]
        month = cols[14]
        siglaUf = cols[26]
        connDisk = sqlite3.connect(fileDb)
        cursor = connDisk.cursor()
        query = f"""
            SELECT * FROM {_self.tableDb}
            WHERE {year} BETWEEN ? AND ? AND {siglaUf} = ? ORDER BY {dates} ASC;
        """
        cursor.execute(query, (yearStart, yearEnd, uf))
        results = []
        for fetch in cursor.fetchall():
            monthInt = int(fetch[14])
            yearInt = int(fetch[1])
            if monthInt in monthsDict[yearInt]:
                results.append(fetch)
        connDisk.close() 
        optsName = sorted(list(set([result[15] for result in results])))
        nOptsName = len(optsName)
        optsName = sorted(optsName, key=lambda w: unidecode(w).lower())
        return(optsName, results) 

    async def downPdfAsync(self, url: str, maxRetries: int = 3, delay: float = 1.0):
        async with httpx.AsyncClient() as client:
            for attempt in range(1, maxRetries + 1):
                try:
                    response = await client.get(url, timeout=5.0)
                    response.raise_for_status()
                    return response.content
                except (httpx.RequestError, httpx.HTTPStatusError) as e:
                    if attempt == maxRetries:
                        raise e
                    await asyncio.sleep(delay)
                    delay *= 1.5  
    
    @st.cache_data(show_spinner=False, ttl=30, max_entries=15)
    async def createAudVoice(_self, text: str, voice: str) -> bytes:
        communicate = edge_tts.Communicate(text, voice)
        audio_buffer = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])
        audio_buffer.seek(0)
        return audio_buffer.read()
                    
    @st.cache_data(show_spinner=False, ttl=30, max_entries=15)
    def seleniumImgPdf(_self, urlDown): 
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")  
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            driver = webdriver.Chrome(options=chrome_options)
            driver.get(urlDown)
            print_options = PrintOptions()
            print_options.orientation = "portrait"
            print_options.background = True  
            pdfBase64 = driver.print_page(print_options=print_options)
            pdfBytes = base64.b64decode(pdfBase64)
            return pdfBytes
        except:
            return "" 
        finally:
            driver.quit()
            
    @st.cache_data(show_spinner=False, ttl=30, max_entries=15)
    def seleniumRendPdf(_self, urlDown): 
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")  
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            settings = {
                    "recentDestinations": [{
                        "id": "Save as PDF",
                        "origin": "local",
                        "account": ""
                    }],
                    "selectedDestinationId": "Save as PDF",
                    "version": 2,
                    "isHeaderFooterEnabled": False, 
                    "isLandscapeEnabled": False     
            }
            chrome_options.add_argument(f'--kiosk-printing')
            driver = webdriver.Chrome(options=chrome_options)
            driver.get(url)
            print_options = {
                    'landscape': False,
                    'displayHeaderFooter': False,
                    'printBackground': True, 
                    'preferCSSPageSize': True
            }
            result = driver.execute_cdp_cmd("Page.printToPDF", print_options)
            pdfBytes = base64.b64decode(result['data'])            
            return pdfBytes
        except:
            return "" 
        finally:
            driver.quit()
    
    @st.cache_data(show_spinner=False, ttl=30, max_entries=15)
    def saveDownPdf(_self, files): 
        try:
            fileCount = {}
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
                for file in files:
                    nameDf = file["df"]
                    nameFile = file["name"]
                    fileBytes = file["bytes"]
                    fileCount.setdefault(nameDf, 0)
                    fileCount[nameDf] += 1
                    zip_file.writestr(nameFile, fileBytes)
            buffer.seek(0)
            textCount = ''
            allCount = 0
            for file, count in fileCount.items(): 
                addCount = "comprovante" if count <= 1 else "comprovantes"
                textCount += f":material/person: {acessories(count).convertNumber(0)} {addCount} do deputado(a) federal {file}<br>"
                allCount += count
            addAllCount = "comprovante" if count <= 1 else "comprovantes"
            textCount += f":material/functions: {acessories(allCount).convertNumber(0)} {addAllCount} (total)<br>"   
            return(buffer, textCount)
        except:
            return "" 

    @st.cache_data(show_spinner=False, ttl=30, max_entries=15)
    def saveMergePdf(_self):
        try:
            dataFile = st.session_state[wordKeys[14]]
            keys = list(dataFile.keys())
            allBytes = []
            writer = PdfWriter()
            for k, key in enumerate(keys):
                data = dataFile[key][0]
                byte = data[-1]
                reader = PdfReader(BytesIO(byte))
                for page in reader.pages:
                    writer.add_page(page)
                    buffer = BytesIO()
                    writer.write(buffer)
            return buffer
        except: 
            return "" 

    @st.cache_data(show_spinner=False, ttl=30, max_entries=15)
    def createWord(_self, allDataBytes, categ):
        doc = Document() 
        section = doc.sections[0]
        section.orientation = WD_ORIENT.LANDSCAPE
        new_width, new_height = section.page_height, section.page_width
        section.page_width = new_width
        section.page_height = new_height
        keysData = list(allDataBytes.keys())
        dataUrl = ""
        newKeyData = {}
        nSymb = 25
        emptyLine = '.'*nSymb
        for k, key in enumerate(keysData): 
            data = allDataBytes[key]
            nData = len(data)
            dataCols = data[0].columns.tolist()
            nCols = len(dataCols)
            newData = []
            for d, dat in enumerate(data):
                if d%2 == 0:
                    dataCombo = []
                    dataCombo.append(dat)
                else:
                    dataCombo.append(dat)
                    newData.append(dataCombo)
            nNews = len(newData)
            newKeyData[key] = nNews
            exprDf = f"deputado(a) federal {key}"
            exprDfAll = f"{exprDf} - {nNews} lançamento(s)"
            doc.add_heading(f"👨🏻‍💻 {exprDfAll}", 2)
            for n in range(nNews):
                new = newData[n]
                dataDf = new[0]
                dataByte = new[1]
                jump = any([dataByte is None, not dataByte])
                valRang = 29 if n == 0 else 31
                if jump: 
                    valRang += 1
                try:
                    newPos = newData[n-1]
                    dataBytePos = newPos[1]
                    jumpPos = any([dataBytePos is None, not dataBytePos])
                    if not jumpPos: 
                        valRang += 1
                    if jump: 
                       valRang -= 1
                    else:
                        valRang += 1
                except: 
                    if jump and n != 0: 
                       valRang += 1
                dataCol = lambda w: dataCols[w]
                dataDfCol = lambda w: dataDf[dataCol(w)].iloc[0]
                dataSize = [dataCol(w) + '.'*nSymb*6 for w in range(nCols)]
                wordAlign = [s[:nSymb*4] for s in dataSize]
                if categ == 5:
                    dataAllCols = [[dataCol(w), dataDf[dataCol(w)].iloc[0]] for w in range(nCols)]             
                else:
                    dataAllCols = [[wordAlign[w], dataDf[dataCol(w)].iloc[0]] for w in range(nCols)] 
                dataUrl = dataDf[dataCol(29)].iloc[0]                
                dataAllCols.insert(0, ['campo', 'informação'])
                if categ == 4:
                    for w in range(valRang): 
                        dataAllCols.append([emptyLine, emptyLine])
                exprLanc = f"lançamento {n+1}/{nNews}"
                doc.add_heading(f"📌 {exprDf} - {exprLanc} (tabela)", 5)
                table = doc.add_table(rows=len(dataAllCols), cols=len(dataAllCols[0]))
                table.style = 'Table Grid'
                table.autofit = False
                table.allow_autofit = False
                table.alignment = WD_TABLE_ALIGNMENT.CENTER
                widths = [Cm(5.0), Cm(18.0)]
                for row in table.rows:
                    for idx, width in enumerate(widths):
                        row.cells[idx].width = width
                for i, line in enumerate(dataAllCols):
                    for j, value in enumerate(line):
                        table.cell(i, j).text = str(value)
                doc.add_page_break()
                if jump:
                    strByte = exprLanc
                    if categ == 5:
                        strByte = f"{dataUrl} - comprovante com download direto falho" if dataByte is None else f"comprovante inexistente"
                    else:
                        strByte = f"comprovante com download direto falho" if dataByte is None else "comprovante inexistente"
                    doc.add_heading(f"🚫 {exprDf} - {exprLanc} ({strByte})", 5)
                    doc.add_page_break()
                else:
                    pdfStream = io.BytesIO(dataByte)
                    pages = pymupdf.open(stream=pdfStream, filetype="pdf")
                    nPages = len(pages)
                    for pg, page in enumerate(pages):
                        pix = page.get_pixmap(dpi=300)  
                        imgBytes = io.BytesIO(pix.tobytes("png"))
                        exprDoc = f"{exprDf} - {exprLanc} (comprovante {dataUrl} - página {pg + 1}/{nPages})"
                        doc.add_heading(f"📌 {exprDoc}", 5)
                        p = doc.add_paragraph()
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER  
                        run = p.add_run()
                        run.add_picture(imgBytes, width=Inches(4))
        bio = io.BytesIO()
        doc.save(bio)
        bio.seek(0)
        return(bio, newKeyData)
    
class main():
    def __init__(self):
        global dataSiteCd, dictPartyAcronym
        dataSiteCd = []
        st.session_state[wordKeys[0]] += 1
        self.dirDbZsdtSt = r"C:\Users\ACER\Desktop\Ecossistema_Câmara_dos_Deputados\down_CD_chunks_Github"
        self.dirDbZsdtGit = "./quotaAll"
        self.placeText = acessories(None).definePlace()
        objDisplay = displayQuery(self.placeText)
        placeHolder = objDisplay.setHtmlPlace(None)
        objDisplay.setPage(0)
        self.isRunning()
        self.fullParty()
        dictPartyAcronym = self.dictPartyAcronym
        self.fileDbZsdt = "cota_parlamentar_CD_scraping.db.zst"
        self.fileDb = "cota_parlamentar_CD_scraping.db"
        self.tableDb = "gastos_cota_CD"
        self.initiationSql()
        placeHolder.empty()
        
    def isRunning(self):
        if os.path.exists(self.dirDbZsdtSt):
            self.dirDbZsdt = self.dirDbZsdtSt
            fileTxt = r'C:\Users\ACER\Desktop\Ecossistema_Câmara_dos_Deputados\down_CD_integration\files_json_zip.txt'
            fileCss = r'C:\Users\ACER\Documents\css\configCotasCd.css'
            st.session_state[addKeys[2]] = r'C:\Users\ACER\Documents\vídeos_budget'
            self.fileParty = r'C:\Users\ACER\Documents\css\partys.txt'
        else:
            self.dirDbZsdt = self.dirDbZsdtGit
            fileTxt = r'fileQuotas/files_json_zip.txt'
            fileCss = 'configCotasCd.css'
            st.session_state[addKeys[2]] = 'allDirs'
            self.fileParty = 'partys.txt'
        with open(fileTxt, 'r', encoding='utf-8') as f:
            readTxt = f.readlines()
        for txt in readTxt:
            dataSiteCd.append(txt)
        with open(fileCss) as f:
            css = f.read()
        st.markdown(f'<style>{css}</style>', unsafe_allow_html=True)
            
    def fullParty(self): 
        with open(self.fileParty, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f.readlines() if line.strip() != ""]
        self.dictPartyAcronym = {}
        for line in lines:
            lineSplit = line.replace("\n", "").split(":")
            partyAcronym = lineSplit[1].strip().split("___")
            party = partyAcronym[0].strip()
            acronym = partyAcronym[1].strip()
            self.dictPartyAcronym[party] = acronym
    
    def initiationSql(self):
        objOperat = operationFiles(self.tableDb)
        objDisplay = displayQuery('Resultado da pesquisa')
        if st.session_state[wordKeys[0]] == 1:
            verifyZsdt = objOperat.mergeFilesZsdt(self.dirDbZsdt, self.fileDbZsdt)
            if not verifyZsdt:
                mensTxt = "Não existe base de dados (:material/database:) para leitura! Por favor, execute a rotina de scraping (:material/search_insights:)!"
                objDisplay.mensAppFail(mensTxt)
        else:
            verifyZsdt = True        
        if verifyZsdt:
            process = psutil.Process(os.getpid())
            memoryInfo = process.memory_info()
            memoryUsedMb = memoryInfo.rss / (1024 * 1024 * 1024)
            if memoryUsedMb > 1:
                mensApp = "Foi extrapolado o limite de 1GB. Modifique as opções selecionadas."
                objDisplay.mensApp(mensApp)
                st.cache_data.clear()
                st.rerun()
            else:
                st.session_state[wordKeys[0]] += 1
                self.sqlRead = objOperat.readFileSqlZsdt(self.fileDbZsdt, self.fileDb)
                self.sqlCols = objOperat.columnSql(self.sqlRead) 
                self.sqlFilters = objOperat.distinctFields(self.sqlRead, self.sqlCols)
                objWindow = windowStream(self.sqlCols, self.sqlFilters, self.fileDb, self.tableDb)
                objWindow.insertWidget()
            
if __name__ == '__main__':
    global wordKeys, seps
    global helpPlace, textPlaceAll
    global voicesOpts, dictButtFloat 
    global dictButtons, addKeys
    helpPlace = {1:[":material/date_range:", "data inicial", "Selecione a data inicial (mês e ano).", 5, 6, "ano", "mês"], 
                 2:[":material/date_range:", "data final", "Selecione a data final (mês e ano).", 7, 8, "ano", "mês"], 
                 3:[":material/flag:", "estado", "Selecione uma unidade federativa por vez", 9, "sigla"], 
                 4:[":material/person_raised_hand:", "deputados federais", "Selecione um ou mais deputados federais por vez", 10, "nome"], 
                 5:[":material/no_accounts:", "deputados federais", "Não existem deputados federais para selecionar.", 10, "nome"]}
    textPlaceAll = ["Executando rotinas do app. Aguarde..."]    
    wordKeys = ['count', 'enableMonthStart', 'enableYearEnd', 'enableMonthEnd', 
                'enableUfs', 'valYearStart', 'valMonthStart', 'valYearEnd', 'valMonthEnd', 
                'valUf', 'valDf', 'countSearch', 'allFillters', 'lastKey', 'allPdfBytes']
    voicesOpts = ["pt-BR-FranciscaNeural", "pt-BR-AntonioNeural"]
    dictButtFloat = {"Informações": ["Informações", "keyButton_info", ":material/info:", "Dá mais informações sobre o aplicativo."], 
                     "Vídeos": ["Vídeos", "keyButton_vídeo", ":material/video_library:", "Exibe vídeos sobre o aplicativo."], 
                     "Áudios": ["Áudios", "keyButton_auds", ":material/select_to_speak:", "Exibe áudios sobre o aplicativo."], 
                     "Links": ["Links", "keyButton_links", ":material/dataset_linked:", "Exibe links da Câmara dos Deputados sobre Cota Parlamentar."], 
                     "Limpeza": ["Limpeza", "keyButton_limpeza", ":material/cleaning_services:", "Limpa os dados e vai para o topo da tela."], 
                     "Saída": ["Saída", "keyButton_saída", ":material/exit_to_app:", "Sai do aplicativo."] 
                    }
    keyButt = "keyButton"
    dictButtons = {"tela_original": ["original", f"{keyButt}Original", ":material/screen_search_desktop:", "Exibe os dados originais do site."], 
                   "tela_modificada": ["modificada", f"{keyButt}Modify", ":material/edit_square:", f"Exibe os dados com parcial modificação/adaptação de formato. (Conferir campos marcados por um asterisco.)"], 
                   "tela_grapho": ["gráfico", f"{keyButt}Grapho", ":material/insert_chart:", "Plota gráfico com os dados."], 
                   "tela_errores": ["análise", f"{keyButt}Errores", ":material/category:", "Exibe, analisa e classifica os dados originais da Câmara Federal."],
                   "tela_pdf": ["pdf", f"{keyButt}Pdf", ":material/picture_as_pdf:", "Gera arquivo PDF."], 
                   "tela_word": ["word", f"{keyButt}Word", ":material/text_snippet:", "Gera arquivo Word."]
    }
    addKeys = ['allSounds', 'fieldSel', 'dirAllVds']    
    for w, wordKey in enumerate(wordKeys):
        if w == 0:
            val = 0
        elif w >= 1 and w <= 4:
            val = True
        elif w >= 5 and w <= 9:
            val = None
        elif w in [10, 12]:
            val = []
        elif w == 11:
            val = 0
        elif w == 13:
            val = ""
        else:
            val = {}
        if wordKey not in st.session_state:
            st.session_state[wordKey] = val
    for a, add in enumerate(addKeys):
        if add not in st.session_state: 
            if a in [0, 1]: 
                st.session_state[add] = {}  
            else: 
                st.session_state[add] = "" 
    seps = ["***", "&&&"]
    main()   
#https://budgetcdbrasil-eh29nz9fmk7bkspyv6w3iv.streamlit.app/
    
