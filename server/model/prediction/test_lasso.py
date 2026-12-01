from model.data.performance_analyze import get_dataset_lasso
from model.prediction import get_engine


def main():
    get_dataset_lasso(get_engine())


if __name__ == "__main__":
    main()
