import numpy as np
import random
import torch
import matplotlib.pyplot as plt
import pandas as pd
import os
import re
from collections import Counter
from openai import OpenAI
import pandas as pd

def merge_concat_overlap(
    df1: pd.DataFrame,
    df2: pd.DataFrame,
    company_name_keyword: str,
    how: str = "outer",
    sep: str = ""
) -> pd.DataFrame:

    merged = pd.merge(
        df1, df2,
        on=company_name_keyword,
        how=how,
        suffixes=("", "_dup")
    )

    dup_cols = [c for c in merged.columns if c.endswith("_dup")]

    def combine(a, b):
        if pd.isna(a) or a == "":            # only b has content
            return b
        if pd.isna(b) or b == "":            # only a has content
            return a

        a_str, b_str = str(a).strip(), str(b).strip()
        if a_str == b_str:                   # identical → keep one
            return a_str
        return f"{a_str}{sep}{b_str}"        # different → concatenate

    for dup in dup_cols:
        col = dup[:-4]

        # ↓ Tell numpy the output is “object” so it won’t infer float
        merged[col] = np.vectorize(combine, otypes=[object])(
            merged[col].to_numpy(), merged[dup].to_numpy()
        )
        merged.drop(columns=dup, inplace=True)

    return merged


# --- Example usage -----------------------------------------------------------
# result_df = merge_concat_overlap(result_df, combined, company_name_keyword)

data_dir="../data/"

supplychain_dir=data_dir+"SupplyChain/"


year_list=[2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020]
# year_list=[2018,2019,2020]
# possible_name_keywords=['Company Name','Organisation','account_name','Organization']
table_summary=pd.DataFrame()


question_header_dict={2010:["9.1."],
                       2011:["2.2"],
                       2012:["2.2"],
                       2013:["2.2"],
                       2014:["CC2.2"],
                       2015:["CC2.2"],
                       2016:["CC2.2"],
                       2017:["CC2.2"],
                       2018:["C3.1"],
                       2019:["C3.1"],
                       2020:["C3.1","C-FS3"]}

company_name_keyword_dict={
    2010:"Organisation",
    2011:"Company Name",
    2012:"Organisation",
    2013:"Organisation",
    2014:"Organisation",
    2015:"Organisation",
    2016:"Organisation",
    2017:"account_name",
    2018:"Organization",
    2019:"Organization",
    2020:"Organization"
}

for idx,year in enumerate(year_list):
    filename = "Supply Chain CDP CC "+str(year)+"_Public Data.xlsx"
    year=year_list[idx]
    # print(year)
    question_header_list = question_header_dict[year]
    company_name_keyword = company_name_keyword_dict[year]
    print(f"Processing year: {year} with question headers: {question_header_list} and company name keyword: {company_name_keyword}")
    df_dicts = pd.read_excel(supplychain_dir + filename, sheet_name=None)
    df_names=list(df_dicts.keys())
    # print(df_names)
    result_df= None # Initialize an empty DataFrame to store results
    print(df_names)
    for df_name in df_names:
        df = df_dicts[df_name]

        for question_header in question_header_list:

            # ------------------------------------------------------------------ #
            # 1. Does this DF even contain the columns requested by header?
            # ------------------------------------------------------------------ #
            if not any(col.startswith(question_header) for col in df.columns):
                print(f"[{df_name}] '{question_header}' not found — skipping")
                continue

            row_col = "Row"

            # columns we want to KEEP for the sub-frame
            keep_cols = [
                c for c in df.columns
                if c in (company_name_keyword, row_col)                        # exact
                or c.startswith(question_header)
                or c.startswith("If yes: " + question_header)
            ]

            res = df[keep_cols].copy()        # avoid SettingWithCopy

            # ------------------------------------------------------------------ #
            # 2. Make sure the key column is present.  If not, skip gracefully.
            # ------------------------------------------------------------------ #
            if company_name_keyword not in res.columns:
                print(f"[{df_name}] No column '{company_name_keyword}' in sub-frame — skipping")
                continue

            # ------------------------------------------------------------------ #
            # 3. If Row col is available --> aggregate; else keep rows as-is.
            # ------------------------------------------------------------------ #
            if row_col in res.columns:

                # (a) sort, but return a new DataFrame instead of in-place mutate
                res = res.sort_values([company_name_keyword, row_col])

                # (b) pick concat_cols from res, not the full df
                concat_cols = [c for c in res.columns if c not in (company_name_keyword, row_col)]

                def concat_with_row(group: pd.DataFrame) -> pd.Series:
                    return pd.Series({
                        col: "\t\t\t".join(f"{r[row_col]}: {r[col]}" for _, r in group.iterrows())
                        for col in concat_cols
                    })

                combined = (
                    res.groupby(company_name_keyword, as_index=False)
                    .apply(concat_with_row)
                    .reset_index(drop=True)        # cleaner: drop helper index directly
                )

            else:
                # no 'Row' column → no need to aggregate
                combined = res.copy()

            # ------------------------------------------------------------------ #
            # 4. Merge with running result_df
            # ------------------------------------------------------------------ #
            if result_df is None:
                result_df = combined
            else:
                result_df = merge_concat_overlap(
                    result_df,
                    combined,
                    company_name_keyword=company_name_keyword,
                    how="outer",
                )

    output_name= f"./data/company_answers_{year}.csv"
    result_df.to_csv(output_name, index=False)