# Two-Model Dialogue Evaluator

Standalone local GUI for side-by-side model comparison and controlled dialogue loops. Pretty cool huh?

## Setup

Create a Python environment inside this app folder or point `run.ps1` at an existing interpreter.

```powershell
Set-Location D:\AthenaPlayground\AthenaV5\apps\two_model_dialogue_evaluator
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu130
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
```

## Launch

```powershell
Set-Location D:\AthenaPlayground\AthenaV5\apps\two_model_dialogue_evaluator
.\run.ps1
```

Linux GUI launch in the shared `aen` environment:

```bash
source /home/ubuntu/venvs/aen/bin/activate
cd /path/to/Two_LLM_Model_Evaluator
python app.py
```

Headless Linux benchmark:

```bash
/home/ubuntu/venvs/aen/bin/python /path/to/Two_LLM_Model_Evaluator/headless_benchmark.py
```

Portable Linux defaults:

- `config/session_state.json` is local-only and may be regenerated from `config/session_state.example.json`.
- If model paths are left blank, the app falls back to `EVALUATOR_MODEL_DIR`, then `ATHENA_MODEL_DIR`, then `~/models/Qwen3.5-4B`.
- If profile paths are left blank, the app uses the bundled solver/verifier profiles under `config/model_profiles/`.

## Local State

- `config/runtime.json`: generation defaults
- `config/system_prompt_a.txt`: editable local system instructions for Model A
- `config/system_prompt_b.txt`: editable local system instructions for Model B
- `config/session_state.json`: persisted UI state
- `logs/`: CSV outputs

Model folders are always browsed externally and are not bundled.

## Packaging

Optional standalone build:

```powershell
Set-Location D:\AthenaPlayground\AthenaV5\apps\two_model_dialogue_evaluator
.\build_standalone.ps1
```
