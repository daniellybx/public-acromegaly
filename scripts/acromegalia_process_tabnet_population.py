"""Process the TabNet/DATASUS extraction of resident population by state (UF), 2024.

Raw file: data/raw/ibge_cnv_popsvs2024br200339201_87_254_27.csv
  - Source: https://tabnet.datasus.gov.br/cgi/tabcgi.exe?ibge/cnv/popsvs2024br.def
    (Resident Population - Population Estimates by Municipality, Age and Sex
    2000-2025 - Brazil; RIPSA, CGIAE/SVSA/Ministry of Health; base data: IBGE)
  - Downloaded on: 2026-12-15
  - Query settings: Row = Unidade da Federação; Column = Não ativa;
    Content = População residente; Period = 2024; no additional filters
    (all categories selected); output format = columns separated by ";".

Output: data/processed/tabnet_resident_population_uf_2024.csv
  (uf_code, uf, uf_name, population), UTF-8, one row per state.
"""

import os

import pandas as pd

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
raw_file = os.path.join(base_dir, "data", "raw", "ibge_cnv_popsvs2024br200339201_87_254_27.csv")
output_file = os.path.join(base_dir, "data", "processed", "tabnet_resident_population_uf_2024.csv")

EXPECTED_TOTAL = 212_583_750  # Brazil 2024 total reported in the TabNet file itself

code_to_uf = {
    "11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO",
    "21": "MA", "22": "PI", "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE", "29": "BA",
    "31": "MG", "32": "ES", "33": "RJ", "35": "SP",
    "41": "PR", "42": "SC", "43": "RS",
    "50": "MS", "51": "MT", "52": "GO", "53": "DF",
}

# TabNet exports ISO-8859-1 text with 3 header lines and a source footer
with open(raw_file, encoding="latin-1") as f:
    lines = [line.strip() for line in f]

records = []
tabnet_total = None
for line in lines:
    if ";" not in line or line.startswith('"Unidade da Federa'):
        continue
    label, value = line.rsplit(";", 1)
    label = label.strip('"')
    if label == "Total":
        tabnet_total = int(value)
        continue
    code, name = label.split(" ", 1)
    records.append({"uf_code": code, "uf": code_to_uf[code], "uf_name": name, "population": int(value)})

population = pd.DataFrame(records)

assert len(population) == 27 and set(population["uf"]) == set(code_to_uf.values()), "Expected 27 states"
assert tabnet_total == EXPECTED_TOTAL, f"File total ({tabnet_total}) differs from expected"
assert population["population"].sum() == tabnet_total, "Sum of states differs from TabNet total"

os.makedirs(os.path.dirname(output_file), exist_ok=True)
population.to_csv(output_file, index=False, encoding="utf-8")
print(f"{len(population)} states saved to {output_file}; Brazil total = {population['population'].sum():,}")
