import json
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

# -----------------------
# Função de processamento
# -----------------------
def process_report(filePath):
    try:
        with open(filePath, encoding="utf-8") as f:
            report = json.load(f)
    except UnicodeDecodeError:
        with open(filePath, encoding="utf-16") as f:
            report = json.load(f)

    messages = report.get("messages", [])
    complexity_list = report.get("metrics", {}).get("complexity", [])

    prospector_total_issues = len(messages)

    pylint_map = {
        "unused-import": "warning",
        "unused-wildcard-import": "warning",
        "too-many-locals": "refactor",
        "no-else-continue": "refactor",
        "consider-using-f-string": "convention",
        "import-error": "error",
        "pointless-string-statement": "warning",
        "too-many-arguments": "refactor",
        "too-many-positional-arguments": "refactor",
        "no-else-return": "refactor",
        "inconsistent-return-statements": "refactor",
        "unidiomatic-typecheck": "convention",
        "unnecessary-pass": "warning",
    }

    def categorize(msg):
        src = msg.get("source")
        code = msg.get("code")

        if src == "pylint":
            return pylint_map.get(code, "other")
        if src == "pyflakes":
            return "warning"
        return "other"

    prospector_issues_convention = sum(1 for m in messages if categorize(m) == "convention")
    prospector_issues_warning     = sum(1 for m in messages if categorize(m) == "warning")
    prospector_issues_error       = sum(1 for m in messages if categorize(m) == "error")

    if complexity_list:
        vals = [c.get("complexity", 0) for c in complexity_list]
        prospector_complexity_gt10 = sum(1 for c in complexity_list if c.get("complexity", 0) > 10)
        prospector_complexity_avg  = sum(vals) / len(vals)
    else:
        prospector_complexity_gt10 = None
        prospector_complexity_avg  = None

    return {
        "prospector_total_issues": prospector_total_issues,
        "prospector_issues_convention": prospector_issues_convention,
        "prospector_issues_warning": prospector_issues_warning,
        "prospector_issues_error": prospector_issues_error,
        "prospector_complexity_gt10": prospector_complexity_gt10,
        "prospector_complexity_avg": prospector_complexity_avg,
    }

# -----------------------
# GUI
# -----------------------
def escolher_arquivo():
    filePath = filedialog.askopenfilename(
        title="Selecione o arquivo JSON",
        filetypes=[("JSON files", "*.json"), ("Todos", "*.*")]
    )

    if not filePath:
        return

    try:
        resultado = process_report(filePath)
        mostrar_resultado(resultado)
    except Exception as e:
        messagebox.showerror("Erro", f"Ocorreu um erro ao processar o arquivo:\n{e}")

def mostrar_resultado(resultado):
    janela_resultado = tk.Toplevel(root)
    janela_resultado.title("Resultado do Prospector")
    janela_resultado.geometry("500x400")

    texto = scrolledtext.ScrolledText(janela_resultado, font=("Consolas", 11))
    texto.pack(fill="both", expand=True)

    txt = "\n".join([f"{k}: {v}" for k, v in resultado.items()])
    texto.insert(tk.END, txt)
    texto.config(state="disabled")

# -----------------------
# Janela principal
# -----------------------
root = tk.Tk()
root.title("Analisar arquivo Prospector")
root.geometry("350x150")

btn = tk.Button(root, text="Escolher arquivo JSON", font=("Arial", 12), command=escolher_arquivo)
btn.pack(pady=40)

root.mainloop()
