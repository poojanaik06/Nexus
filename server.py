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

# --- 1. LOAD DATASETS & BUILD ENGINE ---
print("Scanning folder for Kaggle datasets...")
current_dir = os.path.dirname(os.path.abspath(__file__))
all_files = glob.glob(os.path.join(current_dir, "*.csv"))

df_list = []

if not all_files:
    print(f"ERROR: No CSV files found in {current_dir}!")
    df = None
else:
    for file in all_files:
        try:
            temp_df = pd.read_csv(file)
            temp_df.columns = temp_df.columns.str.lower().str.strip()
            standard_df = pd.DataFrame()
            
            # Map the specific columns from your Kaggle datasets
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
            print(f"⚠️ Failed to read {os.path.basename(file)}: {e}")

    if df_list:
        df = pd.concat(df_list, ignore_index=True)
        df = df.dropna()
        
        # Build the mathematical search engine
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = vectorizer.fit_transform(df['search_text']) 
        print(f"🚀 SUCCESS! AI Search engine ready with {len(df)} Kaggle templates.")
    else:
        df = None

@app.post("/enhance")
async def enhance_prompt(data: dict):
    rough_text = data.get("rough_prompt", "").strip()
    
    if df is None or len(df) == 0:
        return {"enhanced_prompt": f"Error: Dataset not loaded. Prompt: {rough_text}"}

    try:
        # --- 2. ALWAYS FIND THE CLOSEST MATCH ---
        user_vector = vectorizer.transform([rough_text])
        similarities = cosine_similarity(user_vector, tfidf_matrix)
        
        best_match_idx = similarities.argmax()
        
        # We grab the golden prompt (No threshold limits anymore!)
        golden_prompt = df.iloc[best_match_idx]['golden_prompt'].strip()
        
        # --- 3. DYNAMIC META-PROMPT COMPILER ---
        # This offline formatting forces the AI to merge your text with the Kaggle rules
        enhanced_text = f"""🎯 CORE OBJECTIVE:
"{rough_text}"

⚙️ EXECUTION FRAMEWORK:
To achieve the highest quality result for my Core Objective above, you must strictly adopt the expert persona, structural formatting, and analytical constraints found in the "Reference Blueprint" below. 

Disregard the specific original subject matter of the Blueprint, but extract its underlying logic and stylistic framework, applying it entirely to my Core Objective.

[REFERENCE BLUEPRINT START]
{golden_prompt}
[REFERENCE BLUEPRINT END]

Take a deep breath, review the framework, and execute the Core Objective now."""

        return {"enhanced_prompt": enhanced_text}
            
    except Exception as e:
        return {"enhanced_prompt": f"Error searching dataset: {e}"}

if __name__ == "__main__":
    print("\n🚀 OFFLINE META-PROMPT COMPILER IS LIVE AT: http://127.0.0.1:8000 🚀\n")
    uvicorn.run(app, host="127.0.0.1", port=8000)