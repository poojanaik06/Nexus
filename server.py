import os
import glob
import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("Scanning folder for Kaggle datasets...")
current_dir = os.path.dirname(os.path.abspath(__file__))
all_files = glob.glob(os.path.join(current_dir, "*.csv"))

df_list = []

if all_files:
    for file in all_files:
        try:
            temp_df = pd.read_csv(file)
            temp_df.columns = temp_df.columns.str.lower().str.strip()
            standard_df = pd.DataFrame()
            
            if 'bad_prompt' in temp_df.columns and 'good_prompt' in temp_df.columns:
                standard_df['search_text'] = temp_df['bad_prompt'].astype(str)
                standard_df['golden_prompt'] = temp_df['good_prompt'].astype(str)
            elif 'instruction' in temp_df.columns and 'improved_instruction' in temp_df.columns:
                standard_df['search_text'] = temp_df['instruction'].astype(str)
                standard_df['golden_prompt'] = temp_df['improved_instruction'].astype(str)
            elif 'instruction' in temp_df.columns and 'v1_prompt' in temp_df.columns:
                standard_df['search_text'] = temp_df['instruction'].astype(str)
                standard_df['golden_prompt'] = temp_df['v1_prompt'].astype(str)
            
            if not standard_df.empty:
                df_list.append(standard_df)
        except Exception as e:
            pass

    if df_list:
        df = pd.concat(df_list, ignore_index=True).dropna()
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = vectorizer.fit_transform(df['search_text']) 
        print(f"🚀 SUCCESS! Dataset Engine loaded {len(df)} templates.")
    else:
        df = None

@app.post("/enhance")
async def enhance_prompt(data: dict):
    rough_text = data.get("rough_prompt", "").strip()
    
    if df is None or len(df) == 0:
        return {"enhanced_prompt": "Error: CSV Datasets not found in folder."}

    try:
        # Find the absolute closest matching Kaggle Prompt
        user_vector = vectorizer.transform([rough_text])
        similarities = cosine_similarity(user_vector, tfidf_matrix)
        best_match_idx = similarities.argmax()
        
        golden_prompt = df.iloc[best_match_idx]['golden_prompt'].strip()
        
        # Merge the Kaggle Template with your specific request
        enhanced_text = f"""[🚀 Python Engine Connected]

{golden_prompt}

--------------------------------------------------
USER'S SPECIFIC TARGET/TOPIC TO APPLY ABOVE RULES TO: 
"{rough_text}"
--------------------------------------------------"""

        return {"enhanced_prompt": enhanced_text}
            
    except Exception as e:
        return {"enhanced_prompt": f"Error: {e}"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)