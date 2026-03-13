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

# --- 1. LOAD YOUR SPECIFIC DATASETS ---
print("Scanning folder for your Kaggle datasets...")

# This forces Python to look in the exact folder where server.py is saved
current_dir = os.path.dirname(os.path.abspath(__file__))
all_files = glob.glob(os.path.join(current_dir, "*.csv"))

df_list = []

if not all_files:
    print(f"ERROR: No CSV files found in {current_dir}!")
    print("Please drag and drop your CSV files into this folder in VS Code.")
    df = None
else:
    for file in all_files:
        try:
            temp_df = pd.read_csv(file)
            temp_df.columns = temp_df.columns.str.lower().str.strip()
            
            standard_df = pd.DataFrame()
            
            # Format 1: examples_dataset.csv (bad_prompt -> good_prompt)
            if 'bad_prompt' in temp_df.columns and 'good_prompt' in temp_df.columns:
                standard_df['search_text'] = temp_df['bad_prompt'].astype(str)
                standard_df['golden_prompt'] = temp_df['good_prompt'].astype(str)
            
            # Format 2: final.csv & validation_final.csv (instruction -> improved_instruction)
            elif 'instruction' in temp_df.columns and 'improved_instruction' in temp_df.columns:
                standard_df['search_text'] = temp_df['instruction'].astype(str)
                standard_df['golden_prompt'] = temp_df['improved_instruction'].astype(str)
                
            # Format 3: Examples.csv (instruction -> v1_prompt)
            elif 'instruction' in temp_df.columns and 'v1_prompt' in temp_df.columns:
                standard_df['search_text'] = temp_df['instruction'].astype(str)
                standard_df['golden_prompt'] = temp_df['v1_prompt'].astype(str)
            
            # If we found matches, add them to our master dataset
            if not standard_df.empty:
                df_list.append(standard_df)
                print(f"✅ Loaded data from: {os.path.basename(file)}")
            else:
                print(f"❌ Skipped {os.path.basename(file)} - Did not recognize the column names.")
                
        except Exception as e:
            print(f"⚠️ Failed to read {os.path.basename(file)}: {e}")

    if df_list:
        df = pd.concat(df_list, ignore_index=True)
        df = df.dropna()
        print(f"\nBuilding mathematical search index for {len(df)} total prompts...")
        
        # Build the offline AI Search Engine
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = vectorizer.fit_transform(df['search_text']) 
        print("🚀 SUCCESS! Search engine is ready.")
    else:
        df = None

@app.post("/enhance")
async def enhance_prompt(data: dict):
    rough_text = data.get("rough_prompt", "")
    
    if df is None or len(df) == 0:
        return {"enhanced_prompt": "Error: Dataset not loaded. Please ensure CSV files are in the folder."}

    try:
        # --- 2. FIND THE CLOSEST KAGGLE PROMPT ---
        user_vector = vectorizer.transform([rough_text])
        similarities = cosine_similarity(user_vector, tfidf_matrix)
        
        best_match_idx = similarities.argmax()
        best_match_score = similarities[0, best_match_idx]
        
        # Fallback if the user types something completely unrelated to the dataset
        if best_match_score < 0.05:
             return {"enhanced_prompt": f"Act as an Expert Consultant. I need help with: {rough_text}\n\nPlease provide a highly detailed, step-by-step response."}

        # --- 3. MERGE AND RETURN ---
        golden_prompt = df.iloc[best_match_idx]['golden_prompt']
        
        # We append your original text at the bottom to ensure the AI applies the 
        # beautiful Kaggle framework to your exact specific request.
        enhanced_text = f"{golden_prompt}\n\n---\n\nApply the framework/style above to this specific request: {rough_text}"

        return {"enhanced_prompt": enhanced_text}
        
    except Exception as e:
        return {"enhanced_prompt": f"Error searching dataset: {e}"}

if __name__ == "__main__":
    print("\n🚀 KAGGLE DATASET SERVER IS LIVE AT: http://127.0.0.1:8000 🚀\n")
    uvicorn.run(app, host="127.0.0.1", port=8000)
