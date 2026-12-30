#!/bin/zsh
cd "${0:A:h}" || exit 1
python_bin=.venv/bin/python
if [[ ! -x "$python_bin" ]]; then
  python_bin="$HOME/Desktop/EvidenceQA_GitHub/EvidenceQA/.venv/bin/python"
fi
if [[ ! -x "$python_bin" ]]; then
  echo "Create the virtual environment using README.md first."
  exit 1
fi
[[ -f ../work/model/model.safetensors ]] && export QA_MODEL="$PWD/../work/model"
[[ -f ../work/bench/roberta/model.safetensors ]] && export QA_ROBERTA="$PWD/../work/bench/roberta"
exec "$python_bin" app.py
