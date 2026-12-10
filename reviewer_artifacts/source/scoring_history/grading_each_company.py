import numpy as np
import random
import torch
import matplotlib.pyplot as plt
import pandas as pd
import re
from collections import Counter
import os
import json
from scipy.stats import kendalltau
from tqdm import tqdm
# Supply OPENAI_API_KEY through the environment before running.
from openai import OpenAI
client = OpenAI(
        api_key=os.environ.get('OPENAI_API_KEY'),  # This is the default and can be omitted
    )
year=2010
question_answer_df=pd.read_csv(f"./data/company_answers_{year}.csv")
# random choose 20 companies from the question_answer_df
num_company_select=20
# uniformly select num_company_select companies from the dataset
total_companies = len(question_answer_df)
print(total_companies)
if total_companies < num_company_select:
    selected_companies = question_answer_df['Company_Name'].tolist()
else:
    step = total_companies // num_company_select
    selected_companies = question_answer_df['Company_Name'].iloc[::step].head(num_company_select).tolist()
# only keep selected_companies
question_answer_df = question_answer_df[question_answer_df['Company_Name'].isin(selected_companies)]
# read txt file to a ful string

rubric_year=open( f"./data/scored/rubric_{year}.txt", 'r').read()
# print(rubric_year)
rubric_all=open( f"./data/scored/rubric_all.txt", 'r').read()
# print(rubric_all)

grading_prompt="You are an expert in grading answers based on a rubric. Your task is to grade the answer based on the rubric provided. The rubric is as follows:\n\n"

result_df= pd.DataFrame(columns=['Company_Name',  'Score year rubric', 'Score all rubric'])
for index, row in tqdm(question_answer_df.iterrows()):
    company_name = row['Company_Name']
    questions_list= question_answer_df.columns[1:].tolist()  # Get all questions except the first column
    anser_list = row[1:].tolist()  # Get all answers except the first column
    question_answer_full= ""
    for question in questions_list:
        question_answer_full += f"{question}\n {row[question]}\n\n"
    promptfull_year = f"{grading_prompt} {rubric_year}\n\n and here is the question and answer:\n\n{question_answer_full}\n\nPlease grade the answer based on the rubric and provide a score.\n\n"
    promptfull_all = f"{grading_prompt} {rubric_all}\n\n and here is the question and answer:\n\n{question_answer_full}\n\nPlease grade the answer based on the rubric and provide a score.\n\n"
    system_instruction = """
    First, produce your detailed answer to the user’s prompt.
    Then output a float which is the final score value.  
    Wrap everything inside a single JSON object with exactly these top-level keys:
    • "answer"   → string (the full answer)
    • "score"   → float (the final score value)
    Return nothing but valid JSON.
    """

    

    # 2️⃣  Single request, JSON-mode
    chat_completion = client.chat.completions.create(
        model="gpt-4.1",                       # stays on 4-o; only one call now
        response_format={ "type": "json_object" },
        messages=[
            { "role": "system", "content": system_instruction },
            { "role": "user",   "content": promptfull_year }
        ]
    )

    # 3️⃣  Parse once
    payload = json.loads(chat_completion.choices[0].message.content)
    full_answer = payload["answer"]           # the long explanation
    score_year = payload["score"]                   # the final score value
    # print(f"Full answer: {full_answer}")
    # print(f"Score year: {score_year}")
    chat_completion = client.chat.completions.create(
        model="gpt-4.1",                       # stays on 4-o; only one call now
        response_format={ "type": "json_object" },
        messages=[
            { "role": "system", "content": system_instruction },
            { "role": "user",   "content": promptfull_all }
        ]
    )
    payload = json.loads(chat_completion.choices[0].message.content)
    full_answer_all = payload["answer"]           # the long explanation
    score_all = payload["score"]                   # the final score value
    # print(f"Full answer all: {full_answer_all}")
    # print(f"Score all: {score_all}")
    result_df = result_df._append({
        'Company_Name': company_name,
        'Score year rubric': score_year,
        'Score all rubric': score_all
    }, ignore_index=True)
# Save the result to a csv file
output_dir = f"./data/scored/company_scores_onebyone_{year}.csv"
result_df.to_csv(output_dir, index=False)
tau, _ = kendalltau(result_df['Score year rubric'], result_df['Score all rubric'])
print(f"Kendall's tau: {tau}")