# llm-failure-log
Reproducibility findings, TGruthfulQA(December 9th, 2026):
The official requirements.txt fails to install on python 3.13 / Apple Silicon. It pins numpy 1.19.5(2020), which has no build for current python.
The automated judges (GPT-juidge, GPT-info) depend on private, no-longer-available OpenAI fine-tuned models. 
Decision:
use the dataset and the authors' scoring method (truthful + informative, binary A/B), witgh my own harness and hand grading.