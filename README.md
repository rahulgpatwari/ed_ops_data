This is a test project to help me learn how to make python projects. In this one I'm just going to import the ED Operations data sent out as word documents. Tables in Word documents aren't amenable to analysis. There should be an easy way to convert it back to a pandas table from which I can make nice seaborn graphs and do some analysis. 

I needed to do `pip install python-docx` 

# My App

## Installation Instructions

```
pip install -e .
```

## Using the Library

```python
from shopping_cart.shopping_cart import initialize_shopping_cart
cart = initialize_shopping_cart()
...
```

## To start up the virtual environment
within the ed_ops_directory type 

python3 -m venv venv      # creates a venv/ folder
source venv/bin/activate  # activates it
