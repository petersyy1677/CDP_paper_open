import pandas as pd
import os
import matplotlib.pyplot as plt
from tqdm import tqdm

year_list=[2010,2011,2012,2013,2014,2015,2016,2017,2018,2019, 2020]
res_dict= {}
question_answer_df=pd.DataFrame(columns=['Company_Name', 'Year', 'Question_answer_full'])
num_company_select=15
for year in tqdm(year_list):
    question_answer_df_year=pd.read_csv(f"./data/company_answers_{year}.csv")
    data_dir = f"./data/scored/company_climate_scores_{year}.csv"
  
    data=pd.read_csv(data_dir)

    # Sort the dataframe by the total score in descending order
    data = data.sort_values(by=data.columns[-1], ascending=False)
    
    # uniformly select num_company_select companies from the dataset
    total_companies = len(data)
    if total_companies < num_company_select:
        selected_companies = data['Company_Name'].tolist()
    else:
        step = total_companies // num_company_select
        selected_companies = data['Company_Name'].iloc[::step].head(num_company_select).tolist()
    # check if the selected companies are in the question_answer_df_year if not select another nearby one
    selected_companies = [company for company in selected_companies if company in question_answer_df_year['Company_Name'].values]
    if len(selected_companies) < num_company_select:
        # if not enough companies, select the residual random ones from the question_answer_df_year
        remaining_companies = question_answer_df_year['Company_Name'].tolist()
        remaining_companies = [company for company in remaining_companies if company not in selected_companies]
        additional_companies = remaining_companies[:num_company_select - len(selected_companies)]
        selected_companies.extend(additional_companies)
        selected_companies = selected_companies[:num_company_select]  # Ensure we only have num_company_select companies
        
        

    res_dict[year] = selected_companies
    for company in selected_companies:
        question_answer_full=""
        # find the company in the question_answer_df_year
        company_row = question_answer_df_year[question_answer_df_year['Company_Name'] == company]
        # print(company_row)
        # print("===========================================")
        # append the column name and column value to the question_answer_full
        if not company_row.empty:
            for col in question_answer_df_year.columns[1:]:
                if pd.notna(company_row[col].values[0]):
                    question_answer_full += f"{col}: {company_row[col].values[0]}\n"
        
        # print(question_answer_full)
        question_answer_df = question_answer_df._append({
            'Company_Name': company,
            'Year': year,
            'Question_answer_full': question_answer_full.strip()
        }, ignore_index=True)
# Save the selected companies to a new CSV file
output_dir = "./data/scored/selected_companies.csv"
res_df = pd.DataFrame(res_dict)
res_df.to_csv(output_dir, index=False)
question_answer_df.to_csv("./data/scored/question_answer_df.csv", index=False)