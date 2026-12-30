# DAI6 - MLOps

## Slide 1

MLOps: Machine Learning Operations
Data & AI 6
Geert De Paepe
Based on slides Jan van Sas

## Slide 2

1. What is MLOps?
2. Configuration management
3. Experiment tracking
4. Data Versioning
5. Model Registry
6. Model Deployment Patterns
7. Containerization with Docker
8. CI/CD
9. Model Monitoring
10.MLOps Portfolio Exercise
11.Appendices

## Slide 3

What is MLOps?
KdG
Karel de Grote
Hogeschool

## Slide 4

Introduction
The Problem: Notebook to Production
√ In Jupyter Notebook
X In Production
• Model works great
• Which model version?
• 95% accuracy
• What hyperparameters?
• Fast iterations
• How to deploy?
• Easy visualization
• How to monitor?
• How to update?
87% of ML projects never make it to production!
Kag
Karel de Grote
Hogeschool

## Slide 5

Introduction
What is MLOps?
MLOps = Machine Learning + Operations
Definition: Set of practices to deploy and maintain ML models in production reliably and efficiently
Key Goals:
• Automate ML workflows
• Ensure reproducibility
• Enable collaboration
• Monitor model performance
Kc
• Facilitate continuous improvement
Karel de Grote
Hogeschool

## Slide 6

Introduction
MLOps vs DevOps
Similarities
ML-Specific Challenges
• Version control (Git)
• Data versioning (not just code)
• CI/CD pipelines
• Model versioning
• Automated testing
• Experiment tracking
• Containerization
• Feature engineering
• Monitoring & logging
• Model drift detection
• Retraining strategies
Code + Data + Model = More complexity than traditional software!
KdG
Karel de Grote
Hogeschool

## Slide 7

Configuration
Management
Managing (hyper-)parameters for
your ML experiments
KdG
Karel de Grote
Hogeschool

## Slide 8

• (Hyper-)parameters are in python code
– Each training experiment needs to change Python code
– How about running experiments in parallel?
• How to keep track of the various training experiments?
Configuration Management
The Configuration Management Problem

## Slide 9

• Hydra is a popular open-source Python framework developed primarily by Meta AI research
• Keeping (hyper-)parameters in YAML files
• Overruling parameters on the command line or in a separate experiment file
• Automatic logging
• Parameters sweeping
• pip install hydra-core
Configuration Management
Python Hydra

## Slide 10

Configuration Management
Basic Tutorial
@ -> python decorator: wrapper around a function
config: OmegaConf DictConfig object
Qy
config.yaml
app.py
model:
import hydra
dense_units: [64, 32, 16]
epochs: 20
@hydra.main(config_path=".",
config_name="config") 1usage
learning_rate: 0.0005
def my_app(config):
data:
model = config.model
# attribute style access
/home/gdp/data_part1
dataset = config["data"]
# dictionary style access
/home/gdp/data_part2
output_dir = config.output.directory
output:
eval: True
if
__name.
=
__main_.
directory:
my_app()
.\app.py model.epochs=10
# overrules yaml config
KdG
Karel de Grote
Hogeschool

## Slide 11

Configuration Management
Configuring Experiments
The experiments are in the experiment map
One YAML file per experiment

## Slide 12

Configuration Management
Instantiating Objects
Execution whitelist can be added for security,
y config.yaml
this limits what can be instantiated
model:
app.py
dense_units: [64, 32, 16]
epochs: 20
import hydra
optimizer:
from hydra.utils import instantiate
_target_: tensorflow.keras.optimizers.Adam # Class to instantiate
@hydra.main(config_path=".", config_name="config")
learning_rate: 0.0005
# Init parameters
def my_app(config):
data:
optimizer = instantiate(config.model.optimizer)
- /home/gdp/data_part1
- /home/gdp/data_part2
output:
if
__name_
my_app()
==
main.
eval: True
directory:
KdG
Karel de Grote
Hogeschool

## Slide 13

Configuration Management
Sweeping (Grid Search)
y sweep.yaml
model:
dense_units: ??? # Still needs to be filled in
epochs: 20
optimizer:
_target_: tensorflow.keras.optimizers.Adam
.\app.py --config-name=sweep
learning_rate: 0.0005 # Will be overruled
data:
- /home/gdp/data_part1
Sweeping: hydra mode must be
- /home/gdp/data_part2
MULTIRUN
output:
Sweeper config can also be put in
eval: True
an experiment file
directory:
#
Sweeps over params (grid search)
--config-name overrules the
default filename in app.py
hydra:
mode: MULTIRUN
# Mode for sweeping
Plugins available for other
sweeper:
sweepers like Optuna
params:
model.dense_units: "[64,32],[32,16]"
model.optimizer.learning_rate: 0.001,0.0001
KdG
Karel de Grote
Hogeschool

## Slide 14

Configuration Management
Hydra in Jupyter Notebooks
from hydra import initialize, compose
✓ [6] 13ms
with initialize(config_path="."):
cfg = compose(config_name="config", overrides=["model.epochs=10"])
print(cfg)
√ [7] 74ms
{'model': {'dense_units': [64, 32, 16], 'epochs': 10, 'optimizer':
{'_target_': 'tensorflow.keras.optimizers.Adam', 'learning_rate':
0.0005}}, 'data': ['/home/gdp/data_part1', '/home/gdp/data_part2'],
'output': {'eval': True, 'directory': '.'}}
KdG
Karel de Grote
Hogeschool

## Slide 15

Configuration Management
Mini Exercise 1: Use tutorials to familiarize yourself with hydra
1. Basic Tutorial
华Hydra
Dora ae de
Next▼
Blog
Hydra@GitHub
2. Configuring Experiments
About
Tutorials
Tutorials intro
Getting started
Version: Next
3. Instantiating Objects
Hydra Landscape
Tutorials intro
Version archive
4. Sweeping (Grid Search)
Tutorials
Tutorials intro
V
Basic Tutorial
Basic Tutorial
The Basic Tutorial covers basic Hydra concepts.
Structured Configs Tutorial
5. Hydra in Jupyter Notebooks
Common Patterns
Structured configs
Configuring Hydra
The Structured Configs Tutorial shows how to create strongly typed configurations.
Available Plugins
Reference manual
Edit this page
KdG
Karel de Grote
Hogeschool

## Slide 16

Experiment
Tracking
Keeping track of your ML experiments
KdG
Karel de Grote
Hogeschool

## Slide 17

mlflow
Experiment Tracking
The Experiment Tracking Problem
Common Scenario
• Trained 50 different models
• Tried different hyperparameters
• Changed preprocessing steps
• Used different features
• Which one was the best?
• What were its parameters?
• Can I reproduce it?
Without tracking: "It worked yesterday, I swear!"
KdG
Karel de Grote
Hogeschool

## Slide 18

Experiment Tracking
mlflow
What is Experiment Tracking?
Systematic recording of:
Parameters
Metrics
• Learning rate
• Accuracy
• Batch size
• Loss
• Number of epochs
• F1 score
• Model architecture
• Training time
Artifacts
Metadata
• Model files
• Dataset version
• Plots & visualizations
• Code version (git hash)
• Confusion matrices
• Environment info
• Feature importance
• Timestamp
KdG
Karel de Grote
Hogeschool

## Slide 19

Experiment Tracking
mlflow
Popular Experiment Tracking Tools
MLflow
• Open source, self-hosted
• Works with any ML library
• Model registry included
→ We'll use this!
Weights & Biases (W&B)
• Cloud-based, beautiful UI
• Team collaboration features
Others
KdG
• Neptune.ai, Comet.ml, TensorBoard
Karel de Grote
Hoggehol

## Slide 20

Experiment Tracking
MLflow Basic Concepts
mlflow
Experiment
A collection of runs for a specific task (e.g., "Sentiment Analysis v2")
Run
A single execution of your training code
Parameters
Input settings (learning_rate=0.001, epochs=10)
Metrics
Outputs you want to track (accuracy, loss)
Artifacts
KdG
Files produced (model, plots, data)
Karel de Grote
Hogeschool

## Slide 21

mlflow
Experiment Tracking
Installing and Starting MLflow
田
mlflow.ps1×
#
Activate the venv
venv\scripts\activate.ps1
# Install MLflow
pip install mlflow
# Start MLflow locally on laptop
# For starting a multi-user production server use: mlflow server --port 5000
mlflow ui
#
Surf to http://localhost:5000/
KdG
Karel de Grote
Hogeschool

## Slide 22

mlflow
Experiment Tracking
MLflow Quickstart
mlflow.set_tracking_uri(uri="http://127.0.0.1:5000")
mlflow.set_experiment("MLflow Quickstart")
with mlflow.start_run():
mlflow.log_params(params)
# Log the hyperparameters
mlflow.log_metric("accuracy", accuracy)
# Log the metric
mlflow.set_tag("Training Info", "LR model for iris data")
# Add tag
signature = infer_signature(X_train, model.predict(X_train))
# Detects input & output schema
model_info = mlflow.sklearn.log_model(
# Log the model
sk_model=model,
name="iris_model",
signature=signature,
input_example=X_train,
registered_model_name="tracking-quickstart",
# With registered_model_name: model also uploaded in registry
KdG
Karel de Grote
Hogeschool

## Slide 23

mlflow
Experiment Tracking
Mini Exercise 2: Run the 5-minute Quickstart on your laptop
MLflow: A Tool for Managing the Machine Learning
Lifecycle
MLflow is an opt
prooelss. MUflow focuses on the fell lifecycle for machine learning projects. ensuring that each phase is manageable, raceable, and reproduoble.
MLflow Getting Started Resources
pe at e a a se Ae se
spec e s nds
mlflow
Learn about MLflow
MLflow Basics
Deep Learning
3.16.0
Welcome to MLflow
Learn about the core components of MLflow
GenAl
Model training
Getting Started
Quickstarts
Learn Core Components
Home
Recent Experiments
Get Started with MLflow in our 5- minute tutorial
Experiments
Guides
Do
Evaluation
Model registry
Name
Time created
UI
mlflow
MLOPS
MLflow Demo Experiment ⑦
09/14/2026, 09:33:30 AM
MLflow Quickstart
09/14/2026, 10:10:08 AM
Default
09/14/2026, 09:24:37 AM
Tracking
Deployment
Registry
KdG
Karel de Grote
Hogeschool

## Slide 24

mlflow
Experiment Tracking
MLflow for Deep Learning
MLflow for Deep Learning
MLflow for ML Models provides comprehensive experiment tracking, model management, and deployment capabilities for deep learning workflows.
Get Started
K
PyTorch
1F
TensorFlow
PyTorch Guide
TensorFlow Guide
Keras Guide
Track custom PyTorch training loops
Integrate Tensorflow models with
Use Keras 3.0 multi-backend
with automatic metric and artifact
autologging and TensorBoard
capabilities with unified MLflow
logging.
visualization support.
tracking.
View gulde –
View gulde –
View gulde →
spaCy
SBERT.net
spaCy Guide
Transformers Guide
Sentence Transformers
Track spaCy NLP pipelines with
Integrate Hugging Face Transformers
Track embedding models and
automatic logging of model
with MLflow for LLM and NLP model
similarity tasks with sentence-
KdG
performance and artifacts.
tracking.
transformers integration.
Karel de Grote
Hogeschool
View guide –
View gulde –
- (l vulde

## Slide 25

Data Versioning
Treating data like code
KdG
Karel de Grote
Hogeschool

## Slide 26

Data Versioning
DVC
Why Version Data?
The Problem
• Model trained on data_v1.csv
• Data gets updated to data_v2.csv
• Model performance drops
• What changed in the data?
• Can we go back to v1?
The Solution: Data Versioning
√ Track data changes over time
√ Link model to specific data version
√ Reproducible experiments
KdG
√ Detect data drift
Karel de Grote
Hogeschool

## Slide 27

DVC
Data Versioning
Introducing DVC (Data Version Control)
DVC = Git for Data
Version control for data files and ML models
How it works:
• Stores lightweight pointers in Git
• Actual data stored separately (S3, GCS, local)
• Tracks data changes like Git tracks code
Key Features:
• Handle large files efficiently
• Share data with team
Kd
• Reproduce any experiment
Karel de
Hogeschool

## Slide 28

#
Activate the venv
DVC
\venv\DAI6\Scripts\Activate.ps1
Data Versioning
# Install DVC
DVC Get Started
pip install dvc
# Initialize Git
git init
# Ev. add remote
# Initialize DVC
dvc init
dvc remote add -d myremote path_to_map
# Local remote, other: S3, Google Drive, sftp,
git commit -m "Initialize DVC"
#
Committing DVC config
dvc creates .dvc file:
• Pointer to data file
#
Track a data file
dvc add train.csv
• Checksum/Hash of data file
git add train.csv.dvc .gitignore
# Metadata goes in Git
• Small: stored in Git
git commit -m "Add training data"
# If Git remote: git push
Data file itself:
dvc push
# Data itself goes to remote storage
• In .gitignore
Stored on remote storage
# Check status
dvc status
KdG
# Pulling
git pull
# Get metadata
Karel de Grote
Hogeschool
dvc pull
# Get data

## Slide 29

DVC
Data Versioning
Mini Exercise 3: Run the Get Started tutorial on your laptop
DVC by lakeFs
Data Version Control
Doc
Blog
Course
Community
日
Q Search docs
Get Started with DVC
Copy page
Home
> Install
D
Click to watch a video intro.
V
Get Started
How cool would it be to track large datasets and machine learning models alongside your code,
> Data Pipelines
sidestepping all the limitations of storing it in Git? Imagine cloning a repository and
> Experiment Management
immediately seeing your datasets, checkpoints and models staged in your workspace. Imagine
switching to a different version of a 100Gb file in less than a second with a git checkout.
> Example Scenarios
DVC is your "Git for data"!
> User Guide
KdG
Karel de Grote
Hogeschool

## Slide 30

Model Registry
Saving and sharing AI models
KdG
Karel de Grote
Hogeschool

## Slide 31

Model Registry
Saving PyTorch and Tensoflow models
Feature
.pt (PyTorch)
keras (Keras/TensorFlow)
Framework
PyTorch (and PyTorch Lightning)
Keras 3 (and TensorFlow)
What is
Usually only the weights
The complete model: architecture,
saved?
(state_dict ), but can also include
weights, training configuration, and
the entire model.
optimizer state.
Underlying
Usually a ZIP-compressed file
A ZIP archive containing a
Format
containing Pickle serialized data.
config. json (architecture) and
weights in the efficient HDF5 or Native
Keras format.
Security
Lower. Because it uses Pickle, loading
Higher. It is a safe, standalone format
an untrusted . pt file can execute
that does not execute arbitrary code
malicious code.
upon loading.
Portability
If you only save the weights, you need
Highly portable. You can reload the
the original Python code of the model
model in a single line of code without
KdG
architecture to reload it.
needing the original source code.
Karel de Grote
Hogcehol

## Slide 32

Model Registry
Generic Serialization Formats
Pickle (.pkl)
√ Python-specific, easy to use
X Security risks, Python version dependent
Often used for classical models (e.g. sklearn Random Forest)
Joblib (.joblib)
√ Better for large numpy arrays
X Still Python-specific
ONNX (.onnx)
√ Cross-platform, framework-agnostic
X Not all models supported
KdG
Karel de Grote
Hogeschool

## Slide 33

Model Registry
Save and Share trained models
• Use DVC as model registry
• MLOps registries
– MLflow, W&B model registry
• Cloud provider registries
– Azure, AWS, Google Cloud model registry
• Open model registry
– Hugging Face Hub

## Slide 34

Model Registry
Hugging Face
• Hugging Face is a collaborative online platform, the ‘GitHub of AI’
• Allows to build, share, and deploy AI models
– Model Hub: central repository for pre-trained AI models
– Transformers Library: open-source Python library for building AI models
– Datasets: open-source data for training and evaluating AI models
– Spaces: hosting live AI demos

## Slide 35

Model Registry
Hugging Face Hub
田hf_hub.ps1
# Install git-xet
Xet splits big files (e.g. models) in smaller
# See https://hf.co/docs/hub/git-xet
chunks. When uploading a new version,
winget install git-xet # For Windows
only changed chunks are uploaded.
# Check git-xet, make sure git-xet is in PATH
Add model card in README.md
git-xet --version
Other options to upload model:
# Add xet to git
git xet install
• Command line interface
hf upload gdepaepe/dai6 .
#
Create a new "Model" via https://huggingface.co/
• Python
#
Click on your profile icon
from huggingface_hub import upload_folder
#
New Model
upload_folder(folder_path=".",
repo_id="gdepaepe/dai6",
# Clone model repo
repo_type="model")
git clone https://huggingface.co/gdepaepe/dai6
• Manual via the Hugging face website
# Use standard git commands
git add model.onnx README.md
git commit -m "Original model version"
KdG
git push origin main
Karel de Grote
Hogeschool

## Slide 36

Data Versioning
Best Practices: Model Packaging
Include Everything Needed for Inference:
√ Trained model weights
√ Preprocessing pipeline (scalers, encoders)
√ Feature names and order
√ Model metadata (version, training date)
√ Dependencies list
Common Mistake:
Saving only the model, forgetting the preprocessing steps!
KdG
Karel de Grote
Hogeschool

## Slide 37

Model Deployment
Patterns
Convert your model into an
applicatión
KdG
Karel de Grote
Hogeschool

## Slide 38

Deployment
FastAPI
Part 2: Model Deployment Patterns
Batch Inference
Process large datasets offline
Examples: Daily fraud detection, monthly churn prediction
√ Simpler, cheaper
Real-time Inference
Respond to requests immediately
Examples: Recommendation systems, chatbots
More complex, requires API
Streaming
Process continuous data streams
Kd
Examples: Anomaly detection, real-time monitoring
Karel de
Hogesch

## Slide 39

FastAPl
Why REST APIs?
√ Language-agnostic (any client can use)
√ Standard HTTP methods (POST, GET)
√ Easy to scale horizontally
√ Works with existing infrastructure
Typical Endpoints:
POST /predict - Get predictions
GET /health - Check if service is up
GET /metrics - Performance stats
KdG
Karel de Grote
Hogeschool

## Slide 40

FastAPI
Deployment
Introducing FastAPI
Why FastAPI for ML?
√ Fast performance (async support)
√ Automatic API documentation
pip install "fastapi[standard]"
√ Data validation with Pydantic
√ Type hints for better code
√ Easy to learn
Alternatives: Flask, Django REST, gRPC
FastAPI is modern, fast, and ML-friendly!
Kda
Karel de Grote
Hogeschool

## Slide 41

main.py
from fastapi import FastAPI
FastAPI
from pydantic import BaseModel
Deployment
app = FastAPI()
FastAPI Example
class Item(BaseModel):
# Used for data validation
name: str
price: float int
is_offer: bool | None = None
Uvicorn: fast webserver for python which
e
@app.get("L*)
supports asynchrone Python-code (async/await)
def read_root():
return {"Hello": "World"}
FastAPI CLI is available when installed with
"standard" option
@
@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
Development (reload: webserver restarts
param item_id: path parameter, param q: query parameter
automatically when main.py changes):
example:
GET /items/{item_id}?q={some_query}: item_id is a path parameter, q is a query parameter
• fastapi dev main.py
curl -X 'GET'
• uvicorn main:app -reload
'http://127.0.0.1:8000/items/2?q=some_query'
-H 'accept: application/json'
Production:
return {"item_id": item_id, "q": q}
• fastapi run main.py
●
27 @
@app.put("/items/{item_id}")
uvicorn main:app --host 0.0.0.0 --port 8000
def update_item(item_id: int, iten: Item):
param item_id: path parameter, param item: Item
Pydantic is used for input validation
example:
curl -X 'PUT'
KdG
-H 'accept: application/json' -H 'Content-Type: application/json'\
'http://127.0.0.1:8000/items/2'\
-d '{"name": "string", "price": 0, "is_offer": true}'
Karel de Grote
Hogeschool
return {"item_name": item.name, "item_id": item_id}

## Slide 42

FastAPI
Deployment
Mini Exercise 4: Run the Example (+Upgrade) on your laptop
FastAPI
0.1.0
OAS 3.1
/openapi.json
default
GET
Read Root
http://127.0.0.1:8000/docs
GET
/items/{item_id}Read Item
PUT
/items/{item_id} Update Item
Schemas
HTTPValidationError Expand all object
Item Expand all object
ValidationErrorExpand all object
KdG
Karel de Grote
Hogeschool

## Slide 43

start2_fastapi.py
FastAPI
@app.get( path: "L*, response_class=HTMLResponse)
Deployment
def read_root():
return *<html><body><h1>Hello World</h1></body></html>"
FastAPI
@app.get(path:"/items/{item_id}", response_class=HTMLResponse)
def read_item(item_id: int, q: str | None = None):
param item_id: path parameter, param q: query parameter
example:
GET /items/{item_id}?q={some_query}: item_id is a path parameter, q is a query parameter
curl -X 'GET' \
'http://127.0.0.1:8000/items/2?q=some_query'
-H 'accept: text/html'
return f""*
<html>
<body>
<h1>Item {item_id}</h1>
<p>q: {escape(str(g))}</p>
</body>
</html>
@app.post( path: "/items", status_code=201)
# put is idempotent, e.g. updates an item (item_id in path)
# post not idempotent, e.g. creates an item (item_id generates, so not in path)
def create_item(item: Item):
param item: Item; the server generates the item_id
example:
curl -X 'POST' \
'http://127.0.0.1:8000/items'\
KdG
-H 'accept: application/json' -H 'Content-Type: application/json'\
-d '{"name": "string", "price": 0, "is_offer": true}'
Karel de Grote
I I II
Hogeschool
return {"iten_name": item.name, "item_id": next(item_ids)}

## Slide 44

Containerization
with Docker
Package everything together
KdG
Karel de Grote
Hogeschool

## Slide 45

Docker
Why Containerization?
The "It Works on My Machine" Problem
• Different Python versions
• Missing dependencies
• OS-specific issues
• Configuration differences
Solution: Containers
√ Package everything together
√ Runs the same everywhere
√ Isolated from host system
Kd
√ Easy to deploy and scale
Karel de
Hogesch

## Slide 46

Docker
Docker Basics
Image
Blueprint/template (like a class in OOP)
Contains: OS, dependencies, code
Container
Running instance of an image (like an object)
Isolated, lightweight, portable
Dockerfile
Recipe to build an image
Text file with instructions
Registry
Kd
Storage for images (Docker Hub, GitHub Container Registry)
Karel de G
Hogescho

## Slide 47

Docker
Build Container Image with a Dockerfile
Dockerfile
Build Docker container image:
docker build -t NAME DIRECTORY
# Start from base image
D
FROM python:3.13-slim
Run Docker container
# Set working directory
docker run [-d] [-p HOST_PORT:EXPOSED_PORT] NAME
WORKDIR /app
# Copy requirements and install
Push to Docker Hub
COPY requirements.txt .
docker push NAME
RUN pip install -r requirements.txt
# Copy application code
NAME = USER_NAME/IMAGE_NAME[:TAG]
COPY main.py
# Expose port
EXPOSE 8000
# Start application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port",
"8000"]
KdG
Karel de Grote
Hogeschool

## Slide 48

Docker
Docker Best Practices for ML
1. Use specific base images
python:3.9-slim (not :latest)
2. Minimize image size
Use .dockerignore, multi-stage builds
3. Layer caching
Copy requirements first, then code
4. Don't include training data
Only inference code and model
5. Use environment variables
Ko
For configuration (model path, API keys)
Karel de
Hosl

## Slide 49

Deployment
Cloud Deployment Options
AWS SageMaker
Managed ML platform, auto-scaling
Google Cloud Vertex Al
https://docs.cloud.google.com/run/docs/deploying#gcloud
Unified ML platform, TensorFlow optimized
Azure Machine Learning
https://learn.microsoft.com/en-us/azure/container-
instances/container-instances-quickstart-portal
MLOps integration, enterprise features
Simple Options
Heroku, Railway, Render (for prototypes)
Kaa
Karel de Grote
Hogeschool

## Slide 50

Deployment
Scaling Considerations
Horizontal Scaling
Multiple instances behind load balancer
Caching
Cache frequent predictions (Redis)
Async Processing
Use queues for slow models (Celery, RabbitMQ)
GPU Optimization
Batch requests, use GPU-optimized formats
Ka~
Karel de Grote
Hogeschool

## Slide 51

CI/CD
Automating your ML workflows
KdG
Karel de Grote
Hogeschool

## Slide 52

python
CI/CD
Python Project Structure
project_name/
bin/
# Optional
L_ project_name
docs/
# Optional
index.html
source.txt
src/
L project_name/
__init__·py
Pyproject.toml
__main__·py
• Project metadata: name,
module1.py
version, dependencies, ...
module2.py
Setting for tooling, e.g.
for pytest
tests/
Build information, if you
__init__·py
want to create a Python
test_module1.py
package
test_module2.py
LICENSE
README.md
KdG
pyproject.toml
Karel de Grote
Hogeschool

## Slide 53

python
CI/CD
Static code Checking (linting)
Checks PEP 8 code style
Naming convention:
latest
Using Flake8
• Indentation: 4 spaces
Search docs
To start using Flake8, open an interactive shell and run:
Variables: lowercase_with_undercores
Methods/Functions:
lowercase_with_undercores
Frequently Asked Questions
Glossary of Terms Used in Flake8
Documentation
flake8 path/to/code/to/check.py
flake8 path/to/code/
Using Flake8
Constants: UPPERCASE
Writing Plugins for Flake8
0 Note
Private attributes/methods:
Exploring Flake8's Internals
If you have installed Flake8 on a particular version of Python (or on several versions), it may be
_single_leading_underscore or
Release Notes and History
best to instead run python<version> -m flake8.
_double_leading_underscore
Class: CapWords
If you only want to see the instances of a specific warning or error, you can select that error like so:
Modules: lowercase
Bruno
flake8 --select E123,W503 path/to/code/
Test APls. Commit them. Bruno works
Alternate solutions:
with Git, your IDE, and your agents.
Alternatively, if you want to add a specific warning or error to ignore:
• Ruff
Try Bruno
Pylint
Ad by EthicalAds
flake8 --extend-ignore E203,W234 path/to/code/
KdG
Karel de Grote
Hogeschool

## Slide 54

python
CI/CD
Docstrings
• A docstring is a string literal placed inside source code to document a module, class, function, or method
• Regular comments: #
• Docstrings: Use triple quotes (""") right below the definition line and at end
Different styles:
• reStructuredText (reST): used by Sphinx to generate documentation
• Google Style
• NumPy Style
a u n
This is an example of Google style.
Args:
param1: This is the first param.
a u n
param2: This is a second param.
This is a reST style.
Returns:
:param param1: this is a first param
This is a description of what is returned.
:param param2: this is a second param
:returns: this is a description of what is returned
Raises:
:raises keyError: raises an exception
KeyError: Raises an exception.
a u n
u un
KdG
Karel de Grote
Hogeschool

## Slide 55

CI/CD
Type Hints
• Type annotations for variables, function parameters and return values • Not enforced by Python runtime • They can be used by third party tools such as type checkers (e.g. mypy) and IDEs • This helps to improve code readability and provides an opportunity to catch errors before runtime

## Slide 56

pytest
CI/CD
Create a new file called test_sample.py, containing a function, and a test:
Unit testing with pytest
# content of test_sample.py
def func(x):
return x + 1
def test_answer():
pip install pytest pytest-cov
assert func(3) == 5
pytest will look for all test_*. py and
*_test.py files in a directory and all its
The test
subdirectories
$ pytest
In those files, all test* functions and all
== test session starts
test* methods in Test* classes will be
platform linux -- Python 3.x.y, pytest-9.x.y, pluggy-1.x.y
rootdir: /home/sweet/project
executed
collected 1 item
pytest files are in tests project subdirectory
and import from files in src (via pythonpath
test_sample.py F
[100%]
setting)
== FAILURES
pytest setting (e.g. pythonpath, testpaths)
test_answer
can be put in pytest.ini or pyproject.toml
def test_answer():
file
assert func(3) == 5
Test coverage: pytest --cov=dir
E
E
assert 4 == 5
+ where 4 = func(3)
test_sample.py:6: AssertionError
KdG
short test summary info
FAILED test_sample.py::test_answer - assert 4 -- 5
Hogcehol
Karel de Grote
- 1 failed in 0.12s

## Slide 57

CI/CD
What is Cl/CD?
Continuous Integration (CI)
Automatically test code changes
• Run tests on every commit
• Catch bugs early
• Ensure code quality
Continuous Deployment (CD)
Automatically deploy passing changes
• Build Docker images
• Deploy to staging/production
• Faster releases
Kd
Karel de Grote
Hogcehol

## Slide 58

CI/CD
Cl/CD for ML: Special Considerations
Data Testing
Validate schema, check for drift, data quality
Model Testing
Performance thresholds, inference time, edge cases
Integration Testing
API contracts, end-to-end workflows
Automated Retraining
Trigger on schedule or data changes
Kda
Karel de Grote
Hogeschool

## Slide 59

Cl/CD
GitHub Actions Basics
Workflow
YAML file in .github/workflows/
Trigger
on: push, pull_request, schedule
Jobs
Groups of steps that run together
Steps
Kd
Individual tasks (run commands, use actions)
Karel de Grute
Hogeschool

## Slide 60

CI/CD
GitHub Actions Test Workflow
Ω tests.yml
name: Tests # Each workflow is a separate YAML file in .github/workflows
on: push
M
jobs: # Workflow can have multiple jobs (running in parallel)
tests:
runs-on: ubuntu-latest # Job runs in an Ubuntu runner (VM)
steps:
name: Clone repo in runner
uses: actions/checkout@v4 # A pre-built action (with version)
- name: Install Python
uses: actions/setup-python@v5
with:
python-version: "3.13"
name: Install dependencies
run: pip install -r requirements-test.txt
name: Lint # Could also run in a separate job or in a separate workflow
run: flake8 src tests
KdG
name: Run tests
Hogeschool
Karel de Grote
run: pytest

## Slide 61

CI/CD
GitHub Actions Build Workflow
build.yml ×
name: Build Docker Image
on:
push:
branches:
[main]
jobs:
Build:
runs-on: ubuntu-latest # Docker is installed!
steps:
name: Clone repo in runner
uses: actions/checkout@v4
name: Build Container Image
run: docker build -t gdepaepe/flower-web
name: Docker Hub login
uses: docker/login-action@v3
# You will need to create and add secrets here!
KdG
name: Push container to Docker Hub
Karel de Grote
Hogeschool
run: docker push gdepaepe/flower-web

## Slide 62

Cl/CD
Secrets Management
Never Commit Secrets!
• API keys
• Passwords
• Database credentials
• Cloud access tokens
Use GitHub Secrets
Repository Settings → Secrets and Variables → Actions
$MLFLOW_URI
KdG
Karel de Grote
Hogeschool

## Slide 63

Model Monitoring
Ensuring models stay healthy in production
KdG
Karel de Grote
Hogeschool

## Slide 64

Monitoring
Why Models Degrade
Data Drift
Input distribution changes over time
Example: COVID changed shopping patterns
Concept Drift
Relationship between X and y changes
Example: Fraud patterns evolve
Upstream Changes
Data pipeline or feature engineering changes
Kdg
Karel de Grote
Hogeschool

## Slide 65

Monitoring
What to Monitor
Model Performance
Accuracy, precision, recall, F1 (if labels available)
Prediction Distribution
Are predictions still in expected range?
Input Distribution
Feature statistics, null rates, ranges
System Metrics
Latency, throughput, error rates, memory usage
Business Metrics
Kd
User engagement, revenue impact, conversion
Karel de (
Hogcht

## Slide 66

Monitoring
Monitoring Tools
Evidently Al
Open-source, drift detection, reports
Prometheus + Grafana
System metrics, custom dashboards
Cloud-native
AWS CloudWatch, GCP Monitoring, Azure Monitor
Simple Logging
Kd
Log predictions and inputs to database/file
Karel de
Hogeschool

## Slide 67

Monitoring
Alerting & Retraining
Set Thresholds
• Accuracy drops below 90%
• Latency exceeds 500ms
• Error rate above 5%
• Drift score exceeds threshold
Retraining Strategies
• Scheduled (weekly, monthly)
• Triggered by drift detection
• Performance-based triggers
• Manual review and approval
Kd
Karel de
Hogesch.

## Slide 68

MLOps Portfolio
Exercise
KdG
Karel de Grote
Hogeschool

## Slide 69

MLOps
MLOps Portfolio Exercise
• Start from flower_data.py and flower_model.py on Canvas.
• Create a flower classification model, by enhancing the flower dataset and executing hyperparameter tuning.
• Create an application flower_web.py that allows you to upload a flower picture and predicts the type of flower.
• Use (at least) Hydra, MLflow, Git, DVC, FastAPI, pytest, Docker (Hub) and GitHub Actions. Deploy in the cloud.

## Slide 70

Appendices
KdG
Karel de Grote
Hogeschool

## Slide 71

Appendix:
MLOps Resources
KdG
Hogeschool
Karel de Grote

## Slide 72

Resources
Resources for Continued Learning
Books
• "Designing Machine Learning Systems" by Chip Huyen
• "Building Machine Learning Powered Applications" by Emmanuel Ameisen
Courses
• Made With ML (free, practical)
• Full Stack Deep Learning
Communities
• MLOps Community Slack
• r/MachineLearning, r/MLOps
Blogs
Kd
• Chip Huyen's blog, Eugene Yan, Netflix Tech Blog
Karel de Grote
Hogeschool

## Slide 73

Appendix:
Python in Production
KdG
Hogeschool
Karel de Grote

## Slide 74

Category Topic
1. Code quality and Maintainability PEP 8 (coding conventions)
use type hints use formatting tools like flake8, black isort, mypy, ruff unit and integration tests enforced code reviews
2. Dependency Management virtual environment (venv, pipenv, Poetry) pin dependencies (Poetry, PDM) regularly update dependencies, lock in production check for vulnerabilities (pip-audit, safety) latest stable Python 3 version to benefit from performance improvements, security patches and new features
3. Logging & Monitoring use python built-in logging, not print structure logs in JSON, use log aggregators ELK, Datadog, Loki
use log levels consistently (DEBUG, INFO, WARNING, ERROR, CRITICAL)
collect metrics (Prometheus + Grafana, StatsD) set up error tracking (Sentry, Rollbar)
4. Performance and Reliability profile and optimize hotspots (cProfile, line_profiler) use efficient libraries (numpy, pandas, asyncio) where appropriate for CPU-bound tasks, use multiprocessing or offload to C extensions for IO-bound tasks, consider asyncio or concurrency with threads cache results with Redis or functools.lru_cache use timeouts and retries for external calls
5. Security never hardcode secrets - use environment variables or a secrets manager (AWS Secrets Manager, Vault) sanitize inputs, especially when handling user data keep dependencies updated (scan for CVEs) run apps with least privilege principles (no root) validate and sanitize data at boundaries (API inputs, DB queries)

## Slide 75

Category Topic
6. Deployment containerize with Docker for consistency
use orchestration (Kubernetes, ECS, Nomad) or PaaS (Heroku, AWS Elastic Beanstalk automate deployments with CI/CD (GitHub Actions, GitLab CI, Jenkins)
apply blue-green or rolling deployments to reduce downtime
make apps stateless - use external storage/db/cache
7. Configuration Management use 12-factor app principles
store configuration in environment variables or config files, not in code
separate dev/staging/prod configs
8. Database & Persistence use a reliable ORM (e.g. SQLAlchemy, Django ORM) apply migrations with Alembic or Django migrations implement connection pooling always handle transaction rollbacks and retries
9. Observability & Health implement health checks provide metrics endpoints use structured error responses in APIs
10. Scalability use gunicorn + nginx (WSGI) or uvicorn + nginx (ASGI/FastAPI)
horizontal scaling: multiple processes/containers behind a load balancer
use task queues (Celery, RQ, Dramatiq) for background jobs
apply rate limiting and circuit breakers

## Slide 76

Conclusion
Thank You!
Thank You!
Questions?
Good luck with your final presentations!
KdG
Karel de Grote
Hogeschool
