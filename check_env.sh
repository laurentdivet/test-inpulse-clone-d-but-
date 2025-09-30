#!/bin/bash

if [[ "$VIRTUAL_ENV" == "" ]]; then
  echo "⚠️  Le venv n’est PAS activé. Active-le avec : source venv/bin/activate"
else
  echo "✅ venv activé : $VIRTUAL_ENV"
  which python
  which pip
fi

