"""Opt-in strict GPU model diagnostic. Importing this module never starts inference."""
from experiments.model_comparison import main

if __name__=='__main__':
    main()
