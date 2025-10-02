# Recursive Self-Improving LLM Agents with Meta-Cognitive Feedback Loops

A research project exploring how Large Language Model (LLM) agents can recursively improve their performance through self-critique and strategy adaptation, without requiring fine-tuning or model training.

## 🎯 Project Overview

This project implements a self-improving AI system that:

1. **Executes** tasks using an LLM with a given strategy
2. **Critiques** its own output to identify flaws and improvements  
3. **Plans** strategic improvements based on the critique
4. **Adapts** its approach and retries the task
5. **Repeats** this loop until performance improves or max iterations reached

The system achieves self-improvement purely through **prompt engineering** and **meta-cognitive feedback loops** - no model training required!

## 🏗️ Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Executor  │───▶│    Critic    │───▶│   Planner   │
│             │    │              │    │             │
│ Solves task │    │ Finds flaws  │    │ Plans fixes │
│ with given  │    │ & suggests   │    │ & updates   │
│ strategy    │    │ improvements │    │ strategy    │
└─────────────┘    └──────────────┘    └─────────────┘
       ▲                                       │
       │                                       │
       └───────────── Feedback Loop ──────────┘
```

### Core Components

- **`main.py`** - Orchestrates the self-improvement loop
- **`agents/executor.py`** - Executes tasks using LLM calls
- **`agents/critic.py`** - Analyzes outputs and identifies issues
- **`agents/planner.py`** - Plans strategic improvements
- **`tasks/`** - Contains task definitions (math, coding, reasoning)
- **`results/`** - Stores execution logs and performance data

## 🚀 Quick Start

### 1. Setup

```bash
# Clone the repository
git clone <repository-url>
cd recursive-self-improving-llm-agents

# Install dependencies
pip install -r requirements.txt

# Create necessary directories
mkdir -p results memory agents tasks
```

### 2. Run with Mock Responses (No API Keys Required)

```bash
python main.py
```

This will run the system with mock LLM responses, perfect for testing and development.

### 3. Run with Real LLM APIs

To use real LLM APIs, you'll need to:

1. **Get API keys** from OpenAI or Anthropic
2. **Set environment variables**:
   ```bash
   export OPENAI_API_KEY="your-openai-key"
   # or
   export ANTHROPIC_API_KEY="your-anthropic-key"
   ```
3. **Uncomment API dependencies** in `requirements.txt`
4. **Enable real API calls** in the agent constructors:
   ```python
   agent = SelfImprovingAgent(max_iterations=5, use_mock=False)
   ```

## 📋 Sample Tasks

### Math Tasks
- Basic arithmetic: `"What is 35 divided by 5?"`
- Geometry: `"Calculate the area of a circle with radius 4"`
- Algebra: `"Solve for x: 2x + 7 = 19"`

### Coding Tasks  
- Algorithm implementation: `"Write a function to check if a number is prime"`
- Data structures: `"Implement a binary search algorithm"`
- OOP: `"Create a bank account class with deposit/withdraw methods"`

### Reasoning Tasks
- Logic puzzles
- Analytical reasoning
- Problem decomposition

## 🔄 How Self-Improvement Works

### The Feedback Loop

1. **Initial Attempt**: Agent tries to solve the task with a basic strategy
2. **Self-Critique**: Agent analyzes its output, identifying specific issues:
   - Correctness problems
   - Missing steps or explanations  
   - Inefficient approaches
   - Poor structure or clarity

3. **Strategic Planning**: Based on critique, agent plans improvements:
   - Switch to step-by-step approach if lacking detail
   - Add verification steps if accuracy is poor
   - Optimize algorithm if efficiency is the issue
   - Structure reasoning better if logic is unclear

4. **Adaptation**: Agent updates its strategy and tries again
5. **Iteration**: Process repeats until success or max iterations

### Meta-Cognitive Elements

- **Self-awareness**: Agent monitors its own performance
- **Strategy adaptation**: Changes approach based on what worked/failed
- **Learning accumulation**: Builds memory of lessons learned
- **Confidence assessment**: Estimates likelihood of improvement

## 📊 Example Output

```
--- Task: Write a function to check if a number is prime ---

Iteration 1/3 - Score: 4/10
Issues: Missing edge cases, inefficient algorithm
Strategy: Direct → Step-by-step

Iteration 2/3 - Score: 7/10  
Issues: Still inefficient for large numbers
Strategy: Step-by-step → Optimized

Iteration 3/3 - Score: 9/10
Success! Optimized algorithm with proper edge case handling.
```

## 🔧 Configuration

### Adjusting Behavior

```python
# In main.py
agent = SelfImprovingAgent(
    max_iterations=5,    # Max improvement attempts
    use_mock=True       # Use mock vs real API calls
)

# Success threshold (in critic.py)
if critique['success_score'] >= 8:  # Adjust threshold
    # Task considered successful
```

### Adding New Task Types

1. Add task definitions to `tasks/your_tasks.json`
2. Extend critique criteria in `agents/critic.py` 
3. Add strategy templates in `agents/planner.py`

## 📈 Research Applications

This project enables research into:

- **Self-supervised learning** without gradient updates
- **Meta-cognitive AI systems** that monitor their own thinking
- **Prompt engineering optimization** through automated feedback
- **Few-shot learning improvement** via strategy adaptation
- **AI reasoning enhancement** through iterative refinement

## 🔬 Experimental Extensions

### Potential Enhancements

1. **Memory Systems**: Persistent learning across tasks
2. **Multi-Agent Collaboration**: Multiple agents critiquing each other
3. **Task Difficulty Adaptation**: Automatically adjusting complexity
4. **Performance Analytics**: Detailed improvement curve analysis
5. **Cross-Domain Transfer**: Learning from one task type to improve others

### Research Questions to Explore

- How many iterations does it typically take to reach optimal performance?
- Which types of tasks benefit most from self-improvement loops?
- Can agents develop generalizable problem-solving strategies?
- What's the relationship between critique quality and improvement rate?

## 📁 Project Structure

```
recursive-self-improving-llm-agents/
├── main.py                 # Main orchestration loop
├── agents/
│   ├── __init__.py
│   ├── executor.py         # Task execution agent
│   ├── critic.py          # Output critique agent  
│   └── planner.py         # Strategy planning agent
├── tasks/
│   ├── math_tasks.json    # Mathematics problems
│   ├── code_tasks.json    # Programming challenges
│   └── reasoning_tasks.json # Logic & reasoning tasks
├── results/               # Execution logs and results
├── memory/               # Optional: persistent learning data
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## 🤝 Contributing

We welcome contributions! Areas of interest:

- New task types and domains
- Improved critique mechanisms  
- Advanced planning strategies
- Performance analysis tools
- Integration with different LLM APIs

## 📜 License

This project is open source. Please cite this work if you use it in your research.

## 🔍 Citation

```bibtex
@misc{recursive-self-improving-llm-agents,
  title={Recursive Self-Improving LLM Agents with Meta-Cognitive Feedback Loops},
  author={[Your Name]},
  year={2024},
  url={[Repository URL]}
}
```

---

**Note**: This project focuses on self-improvement through reasoning and strategy adaptation, not model parameter updates. It demonstrates how meta-cognitive feedback loops can enhance AI performance without traditional training methods.