
import streamlit as st
import pandas as pd
import os

# Nome del file di salvataggio
EXPENSE_FILE = 'spese.csv'

# --- Funzioni di gestione del file CSV ---

def load_expenses():
    """Carica i dati dal file CSV o crea un DataFrame vuoto se il file non esiste."""
    if os.path.exists(EXPENSE_FILE):
        return pd.read_csv(EXPENSE_FILE)
    else:
        # Colonne necessarie per il DataFrame
        return pd.DataFrame(columns=['Categoria', 'Importo', 'Descrizione'])

def save_expenses(df):
    """Salva il DataFrame corrente nel file CSV."""
    df.to_csv(EXPENSE_FILE, index=False)


# Dizionario delle traduzioni
TRANSLATIONS = {
    "it": {
        "title": "💰 Salva spesa", "category": "Categoria", "amount": "Importo", 
        "description": "Descrizione", "add_expense_button": "Aggiungi Spesa", 
        "success_message": "Spesa aggiunta e salvata!", "your_expenses_subheader": "📋 Le tue spese", 
        "total_label": "Totale", "no_expenses_message": "Nessuna spesa registrata", 
        "language_prompt": "Lingua", "currency_prompt": "Valuta",
        "fill_fields_error": "Per favore, compila tutti i campi."
    },
    "en": {
        "title": "💰 Save Expense", "category": "Category", "amount": "Amount", 
        "description": "Description", "add_expense_button": "Add Expense", 
        "success_message": "Expense added and saved!", "your_expenses_subheader": "📋 Your Expenses", 
        "total_label": "Total", "no_expenses_message": "No expenses registered", 
        "language_prompt": "Language", "currency_prompt": "Currency",
        "fill_fields_error": "Please fill in all fields."
    },
    "ko": {
        "title": "💰 지출 저장", "category": "카테고리", "amount": "금액", 
        "description": "설명", "add_expense_button": "지출 추가", 
        "success_message": "지출이 추가되었습니다!", "your_expenses_subheader": "📋 귀하의 지출", 
        "total_label": "총액", "no_expenses_message": "등록된 지출이 없습니다", 
        "language_prompt": "언어", "currency_prompt": "통화",
        "fill_fields_error": "모든 필드를 채워주십시오."
    },
    "ja": {
        "title": "💰 支出を保存", "category": "カテゴリー", "amount": "金額", 
        "description": "説明", "add_expense_button": "支出を追加", 
        "success_message": "支出が追加されました！", "your_expenses_subheader": "📋 あなたの支出", 
        "total_label": "合計", "no_expenses_message": "支出は登録されていません", 
        "language_prompt": "言語", "currency_prompt": "通貨",
        "fill_fields_error": "全ての項目を入力してください。"
    }
}

# --- Mappatura delle lingue (rimane invariata) ---
LANG_OPTIONS = ["Italiano", "English", "한국어 (Korean)", "日本語 (Japanese)"]
LANG_CODES = {"Italiano": "it", "English": "en", "한국어 (Korean)": "ko", "日本語 (Japanese)": "ja"}
CURRENCIES = ["€", "$", "£", "¥", "₩", "CHF"]


# --- Inizializzazione session_state (Zaino) ---
# ORA salviamo il DataFrame completo nello zaino, non una lista di oggetti Spesa
if 'expenses_df' not in st.session_state:
    st.session_state.expenses_df = load_expenses() 

if 'language' not in st.session_state:
    st.session_state.language = "it"
if 'currency' not in st.session_state:
    st.session_state.currency = "€" 

# --- Ottieni le traduzioni correnti ---
lang_code = st.session_state.language
T = TRANSLATIONS[lang_code]
C_SYMBOL = st.session_state.currency 


# --- Layout: Titolo, Lingua e Valuta (invariato) ---

col1, col2, col3 = st.columns([3, 1, 1])

with col1:
    st.title(T["title"])

with col2:
    st.caption(T["language_prompt"])
    
    current_lang_name = next(name for name, code in LANG_CODES.items() if code == lang_code)
    current_index = LANG_OPTIONS.index(current_lang_name)

    lang_selection = st.selectbox(
        "Lingua", 
        options=LANG_OPTIONS,
        index=current_index,
        label_visibility="collapsed",
        key="lang_selector" 
    )
    
    if LANG_CODES[lang_selection] != st.session_state.language:
        st.session_state.language = LANG_CODES[lang_selection]
        st.rerun()

with col3:
    st.caption(T["currency_prompt"])
    
    curr_index = CURRENCIES.index(C_SYMBOL) if C_SYMBOL in CURRENCIES else 0
    
    currency_selection = st.selectbox(
        "Valuta",
        options=CURRENCIES,
        index=curr_index,
        label_visibility="collapsed",
        key="curr_selector"
    )

    if currency_selection != C_SYMBOL:
        st.session_state.currency = currency_selection
        st.rerun()

# --- Form principale dell'applicazione ---

with st.form("form_spesa"):
    categoria = st.text_input(T["category"], key="input_categoria")
    
    label_importo = f"{T['amount']} ({C_SYMBOL})"
    importo = st.number_input(label_importo, min_value=0.0, step=0.01, key="input_importo")
    
    descrizione = st.text_input(T["description"], key="input_descrizione")
    
    if st.form_submit_button(T["add_expense_button"]):
        # Aggiungo la validazione qui per evitare di salvare righe incomplete
        if not categoria or importo == 0.0 or not descrizione:
             st.error(T["fill_fields_error"])
        else:
            # 1. Creiamo la nuova riga come un dizionario
            new_expense_data = pd.DataFrame([{
                'Categoria': categoria, 
                'Importo': importo, 
                'Descrizione': descrizione
            }])
            
            # 2. Aggiungiamo la riga al DataFrame (lo zaino)
            st.session_state.expenses_df = pd.concat(
                [st.session_state.expenses_df, new_expense_data], 
                ignore_index=True
            )
            
            # 3. SALVIAMO il DataFrame sul disco!
            save_expenses(st.session_state.expenses_df)
            
            st.success(T["success_message"])

# Visualizza spese
st.subheader(T["your_expenses_subheader"])

# Controlliamo se il DataFrame non è vuoto
if not st.session_state.expenses_df.empty:
    df = st.session_state.expenses_df.copy()
    
    # 1. Calcola il totale
    totale = df['Importo'].sum()

    # 2. Rinominare le colonne per la visualizzazione in base alla lingua
    display_df = df.rename(columns={
        'Categoria': T['category'],
        'Importo': T['amount'],
        'Descrizione': T['description']
    })

    # 3. Formattiamo la colonna dell'importo con il simbolo di valuta
    amount_col_name = T['amount']
    display_df[amount_col_name] = display_df[amount_col_name].apply(
        lambda x: f"{C_SYMBOL} {x:.2f}"
    )
    
    # 4. Mostra i dati
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    st.metric(T["total_label"], f"{C_SYMBOL} {totale:.2f}")
else:
    st.info(T["no_expenses_message"])