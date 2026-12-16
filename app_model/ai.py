"""
ai.py - Week 12: ask an AI model questions about your own data.
"""
from openai import OpenAI, OpenAIError

AI_PROVIDER = "groq"            # "groq" or "openai"
AI_SETTINGS = {
    "groq":   {"base_url": "https://api.groq.com/openai/v1", "model": "openai/gpt-oss-120b"},
    "openai": {"base_url": None,                              "model": "gpt-4o-mini"},
}

SYSTEM_PROMPT = (
    "You are a careful data assistant for World Covid Hub, an app about Covid-19 data by country. "
    "You are given a summary of the app's dataset. Answer using only that summary. " 
    "If the summary does not contain the answer, say so instead of guessing. Keep answers short. "
    "Use simple English, use bullet points when listing more than two items, and write numbers with commas. "
)


def build_data_summary(df):
    # ---- start the summary: row count and column names -----------------------
    lines = [f"The dataset has {len(df)} rows and these columns: {', '.join(df.columns)}."] #starts a LIST of text pieces

    # ---- number columns: count, mean, min, max -------------------------------
    numbers = df.select_dtypes("number").drop(columns=["row_id"], errors="ignore") #keep only columns which have numbers: eg cases, recovered and drops row id
    if not numbers.empty: #if there are number columns
        lines.append("Numeric columns (count, mean, min, max):")
        lines.append(numbers.describe().loc[["count", "mean", "min", "max"]].round(2).to_string()) #allows Ai to answer question such as "what is the average cases?"

    # ---- text columns with few groups: rows per group (e.g. continent) -------
    for column in df.select_dtypes(exclude="number").columns: #a for loop to loop over the TEXT columns (country= 231 rows, continent=6 rows)
        if 1 < df[column].nunique() <= 20: #.nunique() counts how many different values a column has. Between 1 and 20, there's only continent rows that fits this condition so country is skipped
            counts = df[column].value_counts().head(10)
            lines.append(f"Rows per {column}: " + ", ".join(f"{k}: {v}" for k, v in counts.items())) #adds as one line of text 

    # ---- full table: every country's row, so the AI can answer about one country specifically -----
    lines.append("Full table:") #these two lines add every country's row as text
    lines.append(df.drop(columns=["row_id", "active", "critical"], errors="ignore").to_string(index=False)) 
    return "\n".join(lines)


def make_client(api_key):
    settings = AI_SETTINGS[AI_PROVIDER]
    return OpenAI(api_key=api_key, base_url=settings["base_url"])


def ask_ai(question, df, api_key=None, history=None, client=None):
    if client is None:
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."
        client = make_client(api_key)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}, #this is the prompt (the rules)
        {"role": "system", "content": build_data_summary(df)}, #this is the summary abt the dataset
    ]
    messages += history or [] #the chat history
    messages.append({"role": "user", "content": question}) #the user question is added to the history

    try:
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2,
        )
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"
    return response.choices[0].message.content