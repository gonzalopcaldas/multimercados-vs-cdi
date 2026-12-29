# %% [markdown]
# Desempenho dos fundos multimercado brasileiros em relação ao CDI
#
# Autoria: Gonzalo Pereira Caldas
#
# Este arquivo reúne o código em Python da pesquisa, executado no Google Colab em dezembro de 2026. As etapas aparecem na ordem em que foram realizadas:
#
# 1. Piloto com os 20 maiores fundos e cálculo do CDI acumulado.
# 2. Ampliação para os 100 maiores fundos e para a amostra completa de 2026.
# 3. Correção do viés de sobrevivência, com a seleção dos fundos na data inicial de cada horizonte. Esta etapa produz os resultados principais.
# 4. Testes com outros números mínimos de cotistas e por público-alvo.
# 5. Resultados por fase dos juros. Os valores finais são os da segunda execução, posterior à correção das cotas iguais a zero.
# 6. Gráficos.
#
# Os resultados das etapas 1 e 2 são intermediários e não correspondem aos resultados finais, apresentados no relatório. Algumas etapas dependem de arquivos da CVM enviados manualmente ao Colab.
#
# Cópia do código do notebook, na mesma ordem. Foi escrito para o Google Colab e requer os arquivos da CVM.

# %%
cota_inicial = 14.227582
cota_final = 20.986945
retorno = cota_final / cota_inicial - 1
print(f"{retorno:.2%}")

# %%
import pandas as pd

url = "https://dados.cvm.gov.br/dados/FI/DOC/INF_DIARIO/DADOS/inf_diario_fi_202611.zip"
inf = pd.read_csv(url, sep=";", dtype=str, encoding="latin-1")

print(inf.shape)
inf.head()

# %%
dia = inf[inf["DT_COMPTC"] == "2026-11-30"].copy()
print(len(dia))

dia["CNPJ_Classe"] = dia["CNPJ_FUNDO_CLASSE"].str.replace(r"\D", "", regex=True)
dia["VL_QUOTA"] = dia["VL_QUOTA"].astype(float)
dia["VL_PATRIM_LIQ"] = dia["VL_PATRIM_LIQ"].astype(float)

dia.head()

# %%
print("Linhas no dia 30/11:", len(dia))

# %%
import requests, zipfile, io

r = requests.get("https://dados.cvm.gov.br/dados/FI/CAD/DADOS/registro_fundo_classe.zip")
z = zipfile.ZipFile(io.BytesIO(r.content))
print(z.namelist())

cad = pd.read_csv(z.open("registro_classe.csv"), sep=";", dtype=str, encoding="latin-1")

multi = cad[(cad["Classificacao"] == "Multimercado") &
            (cad["Situacao"] == "Em Funcionamento Normal")]
print("Multimercados em funcionamento:", len(multi))

# %%
colunas = ["CNPJ_Classe", "Denominacao_Social", "Exclusivo", "Publico_Alvo"]
base = dia.merge(multi[colunas], on="CNPJ_Classe", how="inner")
print("Multimercados no Informe:", len(base))

base["NR_COTST"] = base["NR_COTST"].astype(float)

amostra = base[(base["Exclusivo"] == "N") &
               (base["Publico_Alvo"].isin(["Público Geral", "Qualificado"])) &
                              (~base["Denominacao_Social"].str.contains("MASTER", na=False)) &
                                             (base["NR_COTST"] >= 50)]
print("Amostra final:", len(amostra))

top20 = amostra.sort_values("VL_PATRIM_LIQ", ascending=False).head(20)
top20[["Denominacao_Social", "VL_PATRIM_LIQ", "NR_COTST"]]

# %%
def cotas_no_dia(mes, data):
      url = f"https://dados.cvm.gov.br/dados/FI/DOC/INF_DIARIO/DADOS/inf_diario_fi_{mes}.zip"
      df = pd.read_csv(url, sep=";", dtype=str, encoding="latin-1")
      col = "CNPJ_FUNDO_CLASSE" if "CNPJ_FUNDO_CLASSE" in df.columns else "CNPJ_FUNDO"
      df = df[df["DT_COMPTC"] == data].copy()
      df["CNPJ_Classe"] = df[col].str.replace(r"\D", "", regex=True)
      df["VL_QUOTA"] = df["VL_QUOTA"].astype(float)
      print(data, "linhas:", len(df))
      return df.drop_duplicates("CNPJ_Classe").set_index("CNPJ_Classe")["VL_QUOTA"]

# %%
top20 = top20.copy()
top20["Cota_30_11_26"] = top20["VL_QUOTA"]
top20["Cota_28_11_25"] = top20["CNPJ_Classe"].map(cotas_no_dia("202511", "2025-11-28"))
top20["Cota_29_11_24"] = top20["CNPJ_Classe"].map(cotas_no_dia("202411", "2024-11-29"))
top20["Cota_30_11_23"] = top20["CNPJ_Classe"].map(cotas_no_dia("202311", "2023-11-30"))
print(top20[["Cota_28_11_25", "Cota_29_11_24", "Cota_30_11_23"]].isna().sum())

# %%
top20["Ret_12m"] = top20["Cota_30_11_26"] / top20["Cota_28_11_25"] - 1
top20["Ret_24m"] = top20["Cota_30_11_26"] / top20["Cota_29_11_24"] - 1
top20["Ret_36m"] = top20["Cota_30_11_26"] / top20["Cota_30_11_23"] - 1
rets = ["Ret_12m", "Ret_24m", "Ret_36m"]
top20[["Denominacao_Social"] + rets].round(4)

# %%
base = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.12/dados"
filtro = "?formato=json&dataInicial=30/11/2023&dataFinal=27/11/2026"
cdi = pd.read_json(base + filtro)
cdi["data"] = pd.to_datetime(cdi["data"], dayfirst=True)
cdi["fator"] = 1 + cdi["valor"].astype(float) / 100
print("Dias úteis:", len(cdi))
cdi.head()

# %%
d = cdi["data"]
fim = d < "2026-11-30"
cdi_12 = cdi.loc[(d >= "2025-11-28") & fim, "fator"].prod() - 1
cdi_24 = cdi.loc[(d >= "2024-11-29") & fim, "fator"].prod() - 1
cdi_36 = cdi.loc[(d >= "2023-11-30") & fim, "fator"].prod() - 1
print(f"CDI 12m: {cdi_12:.2%}")
print(f"CDI 24m: {cdi_24:.2%}")
print(f"CDI 36m: {cdi_36:.2%}")

# %%
top20["Superou_12m"] = top20["Ret_12m"] > cdi_12
top20["Superou_24m"] = top20["Ret_24m"] > cdi_24
top20["Superou_36m"] = top20["Ret_36m"] > cdi_36
sup = ["Superou_12m", "Superou_24m", "Superou_36m"]
print(top20[sup].mean())

# %%
top100 = amostra.sort_values("VL_PATRIM_LIQ", ascending=False)
top100 = top100.head(100).copy()
c25 = cotas_no_dia("202511", "2025-11-28")
c24 = cotas_no_dia("202411", "2024-11-29")
c23 = cotas_no_dia("202311", "2023-11-30")
cnpj = top100["CNPJ_Classe"]
top100["Cota_30_11_26"] = top100["VL_QUOTA"]
top100["Cota_28_11_25"] = cnpj.map(c25)
top100["Cota_29_11_24"] = cnpj.map(c24)
top100["Cota_30_11_23"] = cnpj.map(c23)
cotas = ["Cota_28_11_25", "Cota_29_11_24", "Cota_30_11_23"]
print(top100[cotas].isna().sum())

# %%
ini = cad.drop_duplicates("CNPJ_Classe")
ini = ini.set_index("CNPJ_Classe")["Data_Inicio"]
top100["Data_Inicio"] = top100["CNPJ_Classe"].map(ini)
faltam = top100["Cota_30_11_23"].isna()
cols = ["Denominacao_Social", "Data_Inicio", "NR_COTST"]
top100.loc[faltam, cols]

# %%
fim = top100["Cota_30_11_26"]
top100["Ret_12m"] = fim / top100["Cota_28_11_25"] - 1
top100["Ret_24m"] = fim / top100["Cota_29_11_24"] - 1
top100["Ret_36m"] = fim / top100["Cota_30_11_23"] - 1
r12 = top100["Ret_12m"].dropna()
r24 = top100["Ret_24m"].dropna()
r36 = top100["Ret_36m"].dropna()
print("12m:", len(r12), "fundos", (r12 > cdi_12).mean())
print("24m:", len(r24), "fundos", (r24 > cdi_24).mean())
print("36m:", len(r36), "fundos", (r36 > cdi_36).mean())

# %%
todos = amostra.copy()
cnpj = todos["CNPJ_Classe"]
todos["Cota_30_11_26"] = todos["VL_QUOTA"]
todos["Cota_28_11_25"] = cnpj.map(c25)
todos["Cota_29_11_24"] = cnpj.map(c24)
todos["Cota_30_11_23"] = cnpj.map(c23)
todos["Data_Inicio"] = cnpj.map(ini)
fim = todos["Cota_30_11_26"]
todos["Ret_12m"] = fim / todos["Cota_28_11_25"] - 1
todos["Ret_24m"] = fim / todos["Cota_29_11_24"] - 1
todos["Ret_36m"] = fim / todos["Cota_30_11_23"] - 1
print("fundos:", len(todos))
print("CNPJ repetido:", cnpj.duplicated().sum())
print(todos[["Ret_12m", "Ret_24m", "Ret_36m"]].isna().sum())

# %%
rep = todos[cnpj.duplicated(keep=False)]
cols = ["CNPJ_Classe", "Denominacao_Social", "ID_SUBCLASSE"]
cols = cols + ["VL_QUOTA", "VL_PATRIM_LIQ", "NR_COTST"]
print(rep[cols])

# %%
todos = todos.drop_duplicates("CNPJ_Classe")
print("fundos:", len(todos))

# %%
r = todos[["Ret_12m", "Ret_24m", "Ret_36m"]]
estranho = (r > 1) | (r < -0.5)
susp = todos[estranho.any(axis=1)]
print("suspeitos:", len(susp))
print(susp[["Denominacao_Social", "Ret_12m", "Ret_24m", "Ret_36m"]])

# %%
t = susp[["Denominacao_Social", "Ret_12m", "Ret_24m", "Ret_36m"]].copy()
t["Denominacao_Social"] = t["Denominacao_Social"].str[:35]
print("suspeitos:", len(t))
print(t.round(2).to_string())

# %%
r12 = todos["Ret_12m"].dropna()
r24 = todos["Ret_24m"].dropna()
r36 = todos["Ret_36m"].dropna()
print("12m:", len(r12), (r12 > cdi_12).mean())
print("24m:", len(r24), (r24 > cdi_24).mean())
print("36m:", len(r36), (r36 > cdi_36).mean())
duvida = [1801, 2117, 2477, 2589, 3007, 3190, 4442]
duvida = duvida + [4602, 6306, 7789, 8874, 8888, 11323]
limpo = todos.drop(duvida)
s12 = limpo["Ret_12m"].dropna()
s24 = limpo["Ret_24m"].dropna()
s36 = limpo["Ret_36m"].dropna()
print("sem dúvidas 12m:", len(s12), (s12 > cdi_12).mean())
print("sem dúvidas 24m:", len(s24), (s24 > cdi_24).mean())
print("sem dúvidas 36m:", len(s36), (s36 > cdi_36).mean())

# %%
r = todos[["Ret_12m", "Ret_24m", "Ret_36m"]]
print(r.describe().round(4))
ex = r - [cdi_12, cdi_24, cdi_36]
print("excesso mediano sobre o CDI:")
print(ex.median().round(4))

# %%
print(cad["Situacao"].value_counts())

# %%
url = "https://dados.cvm.gov.br/dados/FI/CAD/DADOS/cad_fi.csv"
antigo = pd.read_csv(url, sep=";", dtype=str, encoding="latin-1")
print(antigo.shape)
print(antigo.columns.tolist())

# %%
print(*antigo.columns, sep="\n")
print(antigo["SIT"].value_counts())

# %%
canc = antigo["DT_CANCEL"].dropna()
print(canc.str[:4].value_counts().sort_index().tail(8))
print("último:", canc.max())

# %%
url = "https://dados.cvm.gov.br/dados/FI/DOC/INF_DIARIO/"
url = url + "DADOS/inf_diario_fi_202311.zip"
i23 = pd.read_csv(url, sep=";", dtype=str, encoding="latin-1")
i23 = i23[i23["DT_COMPTC"] == "2023-11-30"].copy()
col = i23.columns[1]
print(col, len(i23))

# %%
i23["CNPJ_Classe"] = i23[col].str.replace(r"\D", "", regex=True)
velho = antigo["CNPJ_FUNDO"].str.replace(r"\D", "", regex=True)
antigo["CNPJ_Classe"] = velho
no_novo = i23["CNPJ_Classe"].isin(cad["CNPJ_Classe"])
no_antigo = i23["CNPJ_Classe"].isin(velho)
print("só no novo:", (no_novo & ~no_antigo).sum())
print("só no antigo:", (no_antigo & ~no_novo).sum())
print("nos dois:", (no_novo & no_antigo).sum())
print("em nenhum:", (~no_novo & ~no_antigo).sum())

# %%
nenhum = i23[~no_novo & ~no_antigo]
cn = nenhum["CNPJ_Classe"]
print("com cota em 2026:", cn.isin(dia["CNPJ_Classe"]).sum())
arq = z.open("registro_fundo.csv")
rf = pd.read_csv(arq, sep=";", dtype=str, encoding="latin-1")
print("no registro_fundo:", cn.isin(rf["CNPJ_Fundo"]).sum())

# %%
url = "https://dados.cvm.gov.br/dados/FI/CAD/DADOS/"
url = url + "cad_fi_hist.zip"
resp = requests.get(url)
print(resp.status_code)
zh = zipfile.ZipFile(io.BytesIO(resp.content))
print(*zh.namelist(), sep="\n")

# %%
v = rf[rf["CNPJ_Fundo"].isin(cn)]
print(v["Situacao"].value_counts())
ids = cad["ID_Registro_Fundo"]
tem = v["ID_Registro_Fundo"].isin(ids)
print("com classe no cadastro novo:", tem.sum())

# %%
arq = zh.open("cad_fi_hist_classe.csv")
hc = pd.read_csv(arq, sep=";", dtype=str, encoding="latin-1")
print(hc.head(2).T)
h = hc["CNPJ_FUNDO"].str.replace(r"\D", "", regex=True)
hc["CNPJ_Classe"] = h
print("de 25626:", i23["CNPJ_Classe"].isin(h).sum())
print("dos 3413:", cn.isin(h).sum())

# %%
ref = "2023-11-30"
f = hc["DT_FIM_CLASSE"]
vale = (hc["DT_INI_CLASSE"] <= ref) & (f.isna() | (f >= ref))
hc23 = hc[vale].sort_values("DT_INI_CLASSE")
hc23 = hc23.drop_duplicates("CNPJ_Classe", keep="last")
mapa = hc23.set_index("CNPJ_Classe")["CLASSE"]
i23["Classe_23"] = i23["CNPJ_Classe"].map(mapa)
print(i23["Classe_23"].value_counts(dropna=False))

# %%
op = dict(sep=";", dtype=str, encoding="latin-1")
he = pd.read_csv(zh.open("cad_fi_hist_exclusivo.csv"), **op)
hp = pd.read_csv(zh.open("cad_fi_hist_publico_alvo.csv"), **op)
hn = pd.read_csv(zh.open("cad_fi_hist_denom_social.csv"), **op)
print(he.head(2).T)
print(hp.head(2).T)
print(hn.head(2).T)

# %%
def vigente(h, valor, ini, fim):
      h = h.copy()
      c = h["CNPJ_FUNDO"]
      h["id"] = c.str.replace(r"\D", "", regex=True)
      ok = h[fim].isna() | (h[fim] >= ref)
      h = h[ok & (h[ini] <= ref)].sort_values(ini)
      h = h.drop_duplicates("id", keep="last")
      return h.set_index("id")[valor]

# %%
k = i23["CNPJ_Classe"]
ex = vigente(he, "FUNDO_EXCLUSIVO", "DT_INI_ST_EXCLUSIVO", "DT_FIM_ST_EXCLUSIVO")
pu = vigente(hp, "PUBLICO_ALVO", "DT_INI_PUBLICO_ALVO", "DT_FIM_PUBLICO_ALVO")
no = vigente(hn, "DENOM_SOCIAL", "DT_INI_DENOM_SOCIAL", "DT_FIM_DENOM_SOCIAL")
i23["Exclusivo"] = k.map(ex)
i23["Publico"] = k.map(pu)
i23["Nome"] = k.map(no)
m = i23[i23["Classe_23"] == "Multimercado"]
print(m["Exclusivo"].value_counts(dropna=False))
print(m["Publico"].value_counts(dropna=False))

# %%
print("multimercado:", len(m))
m = m[m["Exclusivo"] == "N"]
print("não exclusivo:", len(m))
m = m[m["Publico"].isin(["Público Geral", "Qualificado"])]
print("geral + qualificado:", len(m))
m = m[~m["Nome"].str.contains("MASTER", na=False)]
print("sem master:", len(m))
u23 = m[m["NR_COTST"].astype(float) >= 50].copy()
print("50+ cotistas:", len(u23))
print("CNPJ repetido:", u23["CNPJ_Classe"].duplicated().sum())

# %%
ult = dia.drop_duplicates("CNPJ_Classe")
ult = ult.set_index("CNPJ_Classe")["VL_QUOTA"]
k = u23["CNPJ_Classe"]
u23["Cota_ini"] = u23["VL_QUOTA"].astype(float)
u23["Cota_fim"] = k.map(ult)
u23["Ret_36m"] = u23["Cota_fim"] / u23["Cota_ini"] - 1
vivo = u23["Cota_fim"].notna()
bateu = u23["Ret_36m"] > cdi_36
print("com cota em 2026:", vivo.sum())
print("sem cota em 2026:", (~vivo).sum())
print("bateram o CDI:", bateu.sum())
print("% entre os vivos:", bateu[vivo].mean())
print("% entre todos:", bateu.mean())
dup = dia[dia["CNPJ_Classe"].duplicated()]
print("com subclasses:", k.isin(dup["CNPJ_Classe"]).sum())

# %%
s = k.isin(dup["CNPJ_Classe"])
print("vivos:", bateu[vivo & ~s].mean())
print("todos:", bateu[~s].mean())

# %%
faltam = set(k[~vivo])
raiz = "https://dados.cvm.gov.br/dados/FI/DOC/INF_DIARIO/DADOS/"
meses = pd.period_range("2023-12", "2026-11", freq="M")
partes = []
for p in meses:
    mes = p.strftime("%Y%m")
    t = pd.read_csv(raiz + f"inf_diario_fi_{mes}.zip", **op)
    c = "CNPJ_FUNDO_CLASSE"
    if c not in t.columns: c = "CNPJ_FUNDO"
    t["CNPJ_Classe"] = t[c].str.replace(r"\D", "", regex=True)
    t = t[t["CNPJ_Classe"].isin(faltam)]
    partes.append(t[["CNPJ_Classe", "DT_COMPTC", "VL_QUOTA", "VL_PATRIM_LIQ"]])
    print(mes, len(t))
hist = pd.concat(partes)
print("fundos encontrados:", hist["CNPJ_Classe"].nunique())

# %%
hist["q"] = hist["VL_QUOTA"].astype(float)
hist["pl"] = hist["VL_PATRIM_LIQ"].astype(float)
ok = hist[(hist["q"] > 0) & (hist["pl"] > 0)]
ok = ok.sort_values("DT_COMPTC")
ultima = ok.drop_duplicates("CNPJ_Classe", keep="last")
ultima = ultima.set_index("CNPJ_Classe")
print("com cota válida:", len(ultima))
print(ultima["DT_COMPTC"].str[:4].value_counts().sort_index())

# %%
cdi = cdi.sort_values("data")
acum = cdi["fator"].cumprod().values - 1
x = u23[~vivo].set_index("CNPJ_Classe")
x["Cota_fim"] = ultima["q"]
x["Data_fim"] = pd.to_datetime(ultima["DT_COMPTC"])
x = x.dropna(subset=["Cota_fim"])
x["Ret"] = x["Cota_fim"] / x["Cota_ini"] - 1
n = cdi["data"].searchsorted(x["Data_fim"])
x["CDI_ate"] = acum[n - 1]
x["Bateu"] = x["Ret"] > x["CDI_ate"]
print(x[["Ret", "CDI_ate"]].describe().round(4))
print("bateram até sumir:", x["Bateu"].sum(), "de", len(x))
print("% total:", (bateu.sum() + x["Bateu"].sum()) / len(u23))

# %%
antes = ok.groupby("CNPJ_Classe").tail(11)
antes = antes.drop_duplicates("CNPJ_Classe")
antes = antes.set_index("CNPJ_Classe")
x["Data_antes"] = pd.to_datetime(antes["DT_COMPTC"])
x["Ret_antes"] = antes["q"] / x["Cota_ini"] - 1
n = cdi["data"].searchsorted(x["Data_antes"])
b2 = x["Ret_antes"] > acum[n - 1]
print("bateram, 10 dias antes:", b2.sum())
print("% total:", (bateu.sum() + b2.sum()) / len(u23))
x["Salto"] = (1 + x["Ret"]) / (1 + x["Ret_antes"]) - 1
print("saltos acima de 5%:", (x["Salto"].abs() > 0.05).sum())
t = x.sort_values("Salto", key=abs, ascending=False).head(15)
t["Nome"] = t["Nome"].str[:30]
print(t[["Nome", "Ret_antes", "Ret", "Salto"]].round(2).to_string())
print("datas repetidas:", ok.duplicated(["CNPJ_Classe", "DT_COMPTC"]).sum())

# %%
nomes = rf.drop_duplicates("CNPJ_Fundo", keep="last")
nomes = nomes.set_index("CNPJ_Fundo")["Denominacao_Social"]
k = u23["CNPJ_Classe"]
print("sem nome:", u23["Nome"].isna().sum())
u23["Nome"] = u23["Nome"].fillna(k.map(nomes))
print("ainda sem nome:", u23["Nome"].isna().sum())
mst = u23["Nome"].str.contains("MASTER", case=False, na=False)
print("masters que passaram:", mst.sum())
print(u23.loc[mst, ["CNPJ_Classe", "Nome", "NR_COTST"]])
rep = ok[ok.duplicated(["CNPJ_Classe", "DT_COMPTC"])]
print("fundos com data repetida:", rep["CNPJ_Classe"].nunique())

# %%
par = ok[ok.duplicated(["CNPJ_Classe", "DT_COMPTC"], keep=False)]
dif = par.groupby(["CNPJ_Classe", "DT_COMPTC"])["q"].nunique()
print("datas repetidas:", len(dif))
print("com cotas diferentes:", (dif > 1).sum())
fimd = par["CNPJ_Classe"].map(ultima["DT_COMPTC"])
no_fim = par[par["DT_COMPTC"] == fimd]
print("fundos com repetição no último dia:", no_fim["CNPJ_Classe"].nunique())

# %%
def abrir_dia(mes, data):
      t = pd.read_csv(raiz + f"inf_diario_fi_{mes}.zip", **op)
      t = t[t["DT_COMPTC"] == data].copy()
      c = "CNPJ_FUNDO_CLASSE"
      if c not in t.columns: c = "CNPJ_FUNDO"
      t["CNPJ_Classe"] = t[c].str.replace(r"\D", "", regex=True)
      return t

# %%
i24 = abrir_dia("202411", "2024-11-29")
i25 = abrir_dia("202511", "2025-11-28")
print(len(i24), len(i25))

# %%
ref = "2024-11-29"
c24h = vigente(hc, "CLASSE", "DT_INI_CLASSE", "DT_FIM_CLASSE")
i24["Classe"] = i24["CNPJ_Classe"].map(c24h)
print(i24["Classe"].value_counts(dropna=False))
ref = "2025-11-28"
c25h = vigente(hc, "CLASSE", "DT_INI_CLASSE", "DT_FIM_CLASSE")
i25["Classe"] = i25["CNPJ_Classe"].map(c25h)
print(i25["Classe"].value_counts(dropna=False))
v24 = i24[i24["Classe"].isna()]["CNPJ_Classe"]
v25 = i25[i25["Classe"].isna()]["CNPJ_Classe"]
print("vazios 2024 no cadastro novo:", v24.isin(cad["CNPJ_Classe"]).sum())
print("vazios 2025 no cadastro novo:", v25.isin(cad["CNPJ_Classe"]).sum())

# %%
nv = cad.drop_duplicates("CNPJ_Classe").set_index("CNPJ_Classe")
def montar(t):
    t = t.drop_duplicates("CNPJ_Classe").copy()
    k = t["CNPJ_Classe"]
    a = k.map(vigente(hc, "CLASSE", "DT_INI_CLASSE", "DT_FIM_CLASSE"))
    b = k.map(vigente(he, "FUNDO_EXCLUSIVO", "DT_INI_ST_EXCLUSIVO", "DT_FIM_ST_EXCLUSIVO"))
    c = k.map(vigente(hp, "PUBLICO_ALVO", "DT_INI_PUBLICO_ALVO", "DT_FIM_PUBLICO_ALVO"))
    e = k.map(vigente(hn, "DENOM_SOCIAL", "DT_INI_DENOM_SOCIAL", "DT_FIM_DENOM_SOCIAL"))
    t["Classe"] = a.fillna(k.map(nv["Classificacao"]))
    t["Exclusivo"] = b.fillna(k.map(nv["Exclusivo"]))
    t["Publico"] = c.fillna(k.map(nv["Publico_Alvo"]))
    e = e.fillna(k.map(nv["Denominacao_Social"]))
    t["Nome"] = e.fillna(k.map(nomes))
    return t

# %%
def filtrar(t):
      print("classes:", len(t))
      t = t[t["Classe"] == "Multimercado"]
      print("multimercado:", len(t), "| sem nome:", t["Nome"].isna().sum())
      t = t[t["Exclusivo"] == "N"]
      print("não exclusivo:", len(t))
      t = t[t["Publico"].isin(["Público Geral", "Qualificado"])]
      print("geral + qualificado:", len(t))
      t = t[~t["Nome"].str.contains("MASTER", case=False, na=False)]
      print("sem master:", len(t))
      t = t[t["NR_COTST"].astype(float) >= 50].copy()
      print("50+ cotistas:", len(t))
      return t

# %%
ref = "2024-11-29"
u24 = filtrar(montar(i24))
print("-----")
ref = "2025-11-28"
u25 = filtrar(montar(i25))
g = u25["CNPJ_Classe"].map(nv["Publico_Alvo"])
print("com cadastro novo:", g.notna().sum())
print("público igual:", (g == u25["Publico"]).sum())

# %%
for u in [u24, u25]:
      u["Cota_ini"] = u["VL_QUOTA"].astype(float)
      u["Cota_fim"] = u["CNPJ_Classe"].map(ult)
      print(len(u), "sumidos:", u["Cota_fim"].isna().sum())
f24 = set(u24[u24["Cota_fim"].isna()]["CNPJ_Classe"])
f25 = set(u25[u25["Cota_fim"].isna()]["CNPJ_Classe"])
faltam2 = f24 | f25
print("para buscar:", len(faltam2))

# %%
partes = []
for p in pd.period_range("2024-12", "2026-11", freq="M"):
    mes = p.strftime("%Y%m")
    t = pd.read_csv(raiz + f"inf_diario_fi_{mes}.zip", **op)
    c = "CNPJ_FUNDO_CLASSE"
    if c not in t.columns: c = "CNPJ_FUNDO"
    t["CNPJ_Classe"] = t[c].str.replace(r"\D", "", regex=True)
    t = t[t["CNPJ_Classe"].isin(faltam2)]
    partes.append(t[["CNPJ_Classe", "DT_COMPTC", "VL_QUOTA", "VL_PATRIM_LIQ"]])
    print(mes, len(t))
hist2 = pd.concat(partes)
ok2 = hist2[hist2["VL_QUOTA"].astype(float) > 0]
ok2 = ok2[ok2["VL_PATRIM_LIQ"].astype(float) > 0]
ok2 = ok2.sort_values("DT_COMPTC")
print("fundos encontrados:", ok2["CNPJ_Classe"].nunique())

# %%
def medir(u, ini):
      cd = cdi[cdi["data"] >= ini].sort_values("data")
      ac = cd["fator"].cumprod().values - 1
      ret = u["Cota_fim"] / u["Cota_ini"] - 1
      v = ret.notna()
      bv = (ret > ac[-1]).sum()
      print("CDI:", round(ac[-1], 4), "| fundos:", len(u))
      print("vivos:", v.sum(), "| bateram:", bv, bv / v.sum())
      s = u[~v].set_index("CNPJ_Classe")
      h = ok2[ok2["DT_COMPTC"] > ini]
      for n in [1, 11]:
          p = h.groupby("CNPJ_Classe").tail(n)
          p = p.drop_duplicates("CNPJ_Classe").set_index("CNPJ_Classe")
          p = p.reindex(s.index).dropna()
          r = p["VL_QUOTA"].astype(float) / s["Cota_ini"].loc[p.index] - 1
          pos = cd["data"].searchsorted(pd.to_datetime(p["DT_COMPTC"]))
          bs = (r > ac[pos - 1]).sum()
          print("sumidos:", len(s), "com cota:", len(p), "| bateram:", bs)
          print("TOTAL:", (bv + bs) / len(u))
      print("piso:", bv / len(u))

# %%
print("24 MESES")
medir(u24, "2024-11-29")
print("12 MESES")
medir(u25, "2025-11-28")

# %%
colu = ["CNPJ_Classe", "DT_COMPTC", "VL_QUOTA"]
todas = pd.concat([ok[colu], ok2[colu]])
todas = todas.sort_values("DT_COMPTC")
fim_f = todas.drop_duplicates("CNPJ_Classe", keep="last")
fim_f = fim_f.set_index("CNPJ_Classe")
a = u25.assign(prazo="12m", ini="2025-11-28")
b = u24.assign(prazo="24m", ini="2024-11-29")
c = u23.assign(prazo="36m", ini="2023-11-30")
tudo = pd.concat([a, b, c], ignore_index=True)
print(len(tudo))

# %%
k = tudo["CNPJ_Classe"]
sumiu = tudo["Cota_fim"].isna()
cota = k.map(fim_f["VL_QUOTA"].astype(float))
tudo["Cota_fim"] = tudo["Cota_fim"].fillna(cota)
tudo["Data_fim"] = "2026-11-30"
tudo.loc[sumiu, "Data_fim"] = k.map(fim_f["DT_COMPTC"])
tudo["Sumiu"] = sumiu
cdi = cdi.sort_values("data")
ac = [1.0] + list(cdi["fator"].cumprod())
ac = pd.Series(ac).values
n1 = cdi["data"].searchsorted(pd.to_datetime(tudo["ini"]))
n2 = cdi["data"].searchsorted(pd.to_datetime(tudo["Data_fim"]))
tudo["CDI"] = ac[n2] / ac[n1] - 1
tudo["Ret"] = tudo["Cota_fim"] / tudo["Cota_ini"] - 1
tudo["Bateu"] = tudo["Ret"] > tudo["CDI"]
print(tudo.groupby("prazo")["Bateu"].mean().round(3))

# %%
g = tudo.groupby(["prazo", "Publico"])["Bateu"]
print(g.agg(["mean", "count"]).round(3))
cem = tudo[tudo["NR_COTST"].astype(float) >= 100]
g = cem.groupby("prazo")["Bateu"]
print(g.agg(["mean", "count"]).round(3))

# %%
ref = "2023-11-30"
m23 = montar(i23).assign(prazo="36m", ini=ref)
ref = "2024-11-29"
m24 = montar(i24).assign(prazo="24m", ini=ref)
ref = "2025-11-28"
m25 = montar(i25).assign(prazo="12m", ini=ref)
f = pd.concat([m25, m24, m23], ignore_index=True)
f = f[(f["Classe"] == "Multimercado") & (f["Exclusivo"] == "N")]
f = f[f["Publico"].isin(["Público Geral", "Qualificado"])]
f = f[~f["Nome"].str.contains("MASTER", case=False, na=False)]
nc = f["NR_COTST"].astype(float)
f = f[(nc >= 20) & (nc < 50)].reset_index(drop=True)
f["Cota_ini"] = f["VL_QUOTA"].astype(float)
f["Cota_fim"] = f["CNPJ_Classe"].map(ult)
print(f["prazo"].value_counts())
d = f[f["Cota_fim"].isna()]["CNPJ_Classe"].drop_duplicates()
print("para buscar:", len(d))

# %%
alvo = d.str[:2] + "." + d.str[2:5] + "." + d.str[5:8]
alvo = alvo + "/" + d.str[8:12] + "-" + d.str[12:]
meses = pd.period_range("2023-12", "2026-11", freq="M").strftime("%Y%m")
le = lambda m: pd.read_csv(raiz + f"inf_diario_fi_{m}.zip", **op)
so = lambda t: t[t.filter(like="CNPJ").iloc[:, 0].isin(alvo)]
hist3 = pd.concat([so(le(m)) for m in meses])
cc = hist3.filter(like="CNPJ").bfill(axis=1).iloc[:, 0]
hist3["CNPJ_Classe"] = cc.str.replace(r"\D", "", regex=True)
print("fundos encontrados:", hist3["CNPJ_Classe"].nunique())

# %%
q = hist3["VL_QUOTA"].astype(float)
pl = hist3["VL_PATRIM_LIQ"].astype(float)
o3 = hist3[(q > 0) & (pl > 0)].sort_values("DT_COMPTC")
f3 = o3.drop_duplicates("CNPJ_Classe", keep="last")
f3 = f3.set_index("CNPJ_Classe")
k = f["CNPJ_Classe"]
f["Sumiu"] = f["Cota_fim"].isna()
f["Cota_fim"] = f["Cota_fim"].fillna(k.map(f3["VL_QUOTA"].astype(float)))
f["Data_fim"] = "2026-11-30"
f.loc[f["Sumiu"], "Data_fim"] = k.map(f3["DT_COMPTC"])
n1 = cdi["data"].searchsorted(pd.to_datetime(f["ini"]))
n2 = cdi["data"].searchsorted(pd.to_datetime(f["Data_fim"]))
f["CDI"] = ac[n2] / ac[n1] - 1
f["Ret"] = f["Cota_fim"] / f["Cota_ini"] - 1
f["Bateu"] = f["Ret"] > f["CDI"]
print("sem retorno:", f["Ret"].isna().sum())
print("data fora do período:", (f["Data_fim"] <= f["ini"]).sum())
print(f.groupby("prazo")["Bateu"].agg(["mean", "count"]).round(3))

# %%
t20 = pd.concat([tudo, f], ignore_index=True)
g = t20.groupby("prazo")["Bateu"]
print(g.agg(["mean", "count"]).round(3))
g = t20.groupby(["prazo", "Publico"])["Bateu"]
print(g.agg(["mean", "count"]).round(3))

# %%
from google.colab import files
t20.to_csv("resultados.csv", index=False)
cdi.to_csv("cdi.csv", index=False)
files.download("resultados.csv")
files.download("cdi.csv")

# %%
import pandas as pd
from google.colab import files
files.upload()

# %%
res = pd.read_csv("resultados.csv", dtype={"CNPJ_Classe": str}, low_memory=False)
cdi = pd.read_csv("cdi.csv", parse_dates=["data"])
u23 = res[(res["prazo"] == "36m") & (res["NR_COTST"] >= 50)].copy()
print(len(u23), len(cdi))

# %%
taxa_dia = cdi["valor"] / 100
cdi["aa"] = ((1 + taxa_dia) ** 252 - 1) * 100
mud = cdi[cdi["valor"] != cdi["valor"].shift()]
print(mud[["data", "aa"]].round({"aa": 2}).to_string(index=False))

# %%
files.upload()

# %%
raiz = ""
le = lambda m: pd.read_csv(raiz + f"inf_diario_fi_{m}.zip", sep=";", dtype=str, encoding="latin-1")
num = lambda t: t.filter(like="CNPJ").iloc[:, 0].str.replace(r"\D", "", regex=True)
junta = lambda t: pd.Series(t["VL_QUOTA"].astype(float).values, index=num(t))
unico = lambda s: s[~s.index.duplicated()]
cota = lambda m, dia: unico(junta(le(m).query("DT_COMPTC == @dia")))
p = u23[["CNPJ_Classe", "Nome", "Publico", "Sumiu", "Data_fim"]].copy()
k = p["CNPJ_Classe"]
p["c0"] = u23["Cota_ini"]
p["c1"] = k.map(cota("202405", "2024-05-09"))
p["c2"] = k.map(cota("202409", "2024-09-19"))
p["c3"] = k.map(cota("202506", "2025-06-20"))
p["c4"] = k.map(cota("202603", "2026-03-19"))
p["ultima"] = u23["Cota_fim"]
p["c5"] = p["ultima"].where(~p["Sumiu"])
print(p[["c0", "c1", "c2", "c3", "c4", "c5"]].notna().sum())

# %%
ac = pd.Series([1.0] + list(cdi["fator"].cumprod())).values
pos = lambda s: cdi["data"].searchsorted(pd.to_datetime(s))
dentro = lambda i, f: (p["Data_fim"] > i) & (p["Data_fim"] <= f)
fim = lambda b, i, f: p[b].fillna(p["ultima"].where(dentro(i, f)))
ate = lambda b, f: p["Data_fim"].where(p[b].isna(), f)
ret = lambda a, b, i, f: fim(b, i, f) / p[a] - 1
juro = lambda b, i, f: ac[pos(ate(b, f))] / ac[pos(ate("c0", i))] - 1
fase = lambda n, a, b, i, f: p.assign(fase=n, Ret=ret(a, b, i, f), CDI=juro(b, i, f)).dropna(subset=["Ret"])
teste = fase("todo", "c0", "c5", "2023-11-30", "2026-11-30")
print(len(teste), (teste["Ret"] > teste["CDI"]).sum())

# %%
f1 = fase("1 queda", "c0", "c1", "2023-11-30", "2024-05-09")
f2 = fase("2 parado baixo", "c1", "c2", "2024-05-09", "2024-09-19")
f3 = fase("3 alta", "c2", "c3", "2024-09-19", "2025-06-20")
f4 = fase("4 parado alto", "c3", "c4", "2025-06-20", "2026-03-19")
f5 = fase("5 queda", "c4", "c5", "2026-03-19", "2026-11-30")
fases = pd.concat([f1, f2, f3, f4, f5], ignore_index=True)
fases["Excesso"] = fases["Ret"] - fases["CDI"]
fases["Bateu"] = fases["Excesso"] > 0
g = fases.groupby("fase")
print(g["Bateu"].agg(["mean", "count"]).round(3))
print((g[["Ret", "CDI", "Excesso"]].median() * 100).round(2))
print(fases.groupby(["fase", "Publico"])["Bateu"].mean().unstack().round(3))

# %%
fases.to_csv("fases.csv", index=False)
files.download("fases.csv")

# %%
cs = ["c0", "c1", "c2", "c3", "c4", "c5"]
p[cs] = p[cs].where(p[cs] > 0)

# %%
f1 = fase("1 queda", "c0", "c1", "2023-11-30", "2024-05-09")
f2 = fase("2 parado baixo", "c1", "c2", "2024-05-09", "2024-09-19")
f3 = fase("3 alta", "c2", "c3", "2024-09-19", "2025-06-20")
f4 = fase("4 parado alto", "c3", "c4", "2025-06-20", "2026-03-19")
f5 = fase("5 queda", "c4", "c5", "2026-03-19", "2026-11-30")
fases = pd.concat([f1, f2, f3, f4, f5], ignore_index=True)
fases["Excesso"] = fases["Ret"] - fases["CDI"]
fases["Bateu"] = fases["Excesso"] > 0
g = fases.groupby("fase")
print(g["Bateu"].agg(["mean", "count"]).round(3))
print((g[["Ret", "CDI", "Excesso"]].median() * 100).round(2))
print(fases.groupby(["fase", "Publico"])["Bateu"].mean().unstack().round(3))

# %%
import matplotlib.pyplot as plt
base = res[res["NR_COTST"] >= 50]
v = base.groupby("prazo")["Bateu"].mean() * 100
rot = [f"{x:.1f}%".replace(".", ",") for x in v]
fig, ax = plt.subplots(figsize=(7, 4.5))
b = ax.bar(["12 meses", "24 meses", "36 meses"], v, width=0.5, color="#257de0")
ax.bar_label(b, labels=rot, padding=4, fontsize=12)
ax.set_ylim(0, 50)
ax.set_ylabel("% dos fundos")
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Proporção de fundos que superaram o CDI, por horizonte", loc="left", fontweight="bold", pad=14)
nota = "Períodos encerrados em 30/11/2026. Inclui fundos encerrados, medidos até a última cota."
fonte = "Fonte: CVM (Informe Diário) e Banco Central (SGS 12). Elaboração própria."
fig.text(0.02, -0.06, nota + "\n" + fonte, fontsize=8, color="#666666")
plt.savefig("grafico1.png", dpi=200, bbox_inches="tight")

# %%
v = fases.groupby("fase")["Bateu"].mean() * 100
rot = [f"{x:.1f}%".replace(".", ",") for x in v]
nomes = ["Queda\ndez/23 a mai/24", "Estável no menor nível\nmai a set/24", "Alta\nset/24 a jun/25"]
nomes = nomes + ["Estável no maior nível\njun/25 a mar/26", "Queda\nmar a nov/26"]
fig, ax = plt.subplots(figsize=(9, 4.5))
b = ax.bar(nomes, v, width=0.55, color="#257de0")
ax.bar_label(b, labels=rot, padding=4, fontsize=12)
ax.axhline(50, color="#898781", linewidth=1, linestyle="--")
ax.text(4.45, 51, "50% dos fundos", ha="right", fontsize=9, color="#666666")
ax.set_ylim(0, 65)
ax.set_ylabel("% dos fundos")
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Proporção de fundos que superaram o CDI, por fase de juros", loc="left", fontweight="bold", pad=14)
nota = "Mesmos 1.778 fundos de 30/11/2023, acompanhados em todas as fases. As fases têm durações diferentes."
fig.text(0.02, -0.08, nota + "\n" + fonte, fontsize=8, color="#666666")
plt.savefig("grafico2.png", dpi=200, bbox_inches="tight")

# %%
viv = base[(~base["Sumiu"]) & (base["Cota_fim"] > 0)]
x = viv[viv["prazo"] == "36m"]["Ret"] * 100
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(x, bins=range(-40, 121, 5), color="#257de0", edgecolor="white", linewidth=1)
ax.axvline(44.22, color="#191919", linewidth=1.5)
ax.text(46, ax.get_ylim()[1] * 0.95, "CDI: 44,2%", fontsize=11)
ax.set_xlabel("Retorno em 36 meses (%)")
ax.set_ylabel("Número de fundos")
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Distribuição dos retornos acumulados em 36 meses", loc="left", fontweight="bold", pad=14)
nota = "30/11/2023 a 30/11/2026. Somente fundos com cota nas duas datas. Retornos fora do intervalo de −40% a 120% não são exibidos."
fig.text(0.02, -0.06, nota + "\n" + fonte, fontsize=8, color="#666666")
plt.savefig("grafico3.png", dpi=200, bbox_inches="tight")

# %%
g = viv.groupby("prazo")
t = pd.DataFrame({"Média": g["Ret"].mean(), "Mediana": g["Ret"].median(), "CDI": g["CDI"].max()}) * 100
ax = t.plot.bar(figsize=(8, 4.5), width=0.75, rot=0, color=["#257de0", "#f47230", "#898781"], edgecolor="white", linewidth=2)
rot = lambda c: [f"{y:.1f}%".replace(".", ",") for y in c.datavalues]
_ = [ax.bar_label(c, labels=rot(c), padding=3, fontsize=10) for c in ax.containers]
ax.set_xticklabels(["12 meses", "24 meses", "36 meses"])
ax.set_xlabel("")
ax.set_ylabel("Retorno acumulado (%)")
ax.set_ylim(0, 52)
ax.legend(frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Retorno médio e mediano dos fundos em comparação com o CDI", loc="left", fontweight="bold", pad=14)
nota = "Períodos encerrados em 30/11/2026. Somente fundos com cota no início e no fim de cada período."
ax.figure.text(0.02, -0.03, nota + "\n" + fonte, fontsize=8, color="#666666")
plt.savefig("grafico4.png", dpi=200, bbox_inches="tight")

# %%
b36 = base[(base["prazo"] == "36m") & (base["Cota_fim"] > 0)]
e = (b36["Ret"] - b36["CDI"]) * 100
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(e[e <= 0], bins=range(-60, 1, 4), color="#898781", edgecolor="white", linewidth=1, label="Abaixo do CDI")
ax.hist(e[e > 0], bins=range(0, 61, 4), color="#257de0", edgecolor="white", linewidth=1, label="Acima do CDI")
ax.axvline(0, color="#191919", linewidth=1.5)
ax.set_xlabel("Retorno do fundo menos o CDI (pontos percentuais)")
ax.set_ylabel("Número de fundos")
ax.legend(frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Distribuição do excesso de retorno em relação ao CDI em 36 meses", loc="left", fontweight="bold", pad=14)
nota = "Fundos de 30/11/2023, incluindo os encerrados, medidos até a última cota. Excessos além de ±60 pontos não são exibidos."
fig.text(0.02, -0.06, nota + "\n" + fonte, fontsize=8, color="#666666")
plt.savefig("grafico5.png", dpi=200, bbox_inches="tight")

# %%
files.upload()

# %%
gavea = ["25422714000119", "25682163000122"]
t = pd.concat([le("202610"), le("202611")])
t = t[num(t).isin(gavea)]
t = t[t["VL_QUOTA"].astype(float) > 0].sort_values("DT_COMPTC")
col = t.filter(like="CNPJ").columns[0]
print(t.groupby(col)[["DT_COMPTC", "VL_QUOTA", "VL_PATRIM_LIQ"]].last())
