from src.etl.loader import load_excel

from src.etl.validator import (
    DataValidator,
    check_pk_unique,
    check_null_pk,
    check_url_column,
    check_numeric_column,
    check_company_name
)


def main():

    validator = DataValidator()

    companies = load_excel(
        "data/raw/companies.xlsx"
    )

    print("\nColumns Found:")
    print(companies.columns.tolist())

    # DQ-01
    check_pk_unique(
        companies,
        "companies",
        "id",
        validator
    )

    # DQ-02
    check_null_pk(
        companies,
        "companies",
        "id",
        validator
    )

    # DQ-03
    check_url_column(
        companies,
        "companies",
        "website",
        validator
    )

    check_url_column(
        companies,
        "companies",
        "nse_profile",
        validator
    )

    check_url_column(
        companies,
        "companies",
        "bse_profile",
        validator
    )

    # DQ-04
    check_numeric_column(
        companies,
        "companies",
        "face_value",
        validator
    )

    check_numeric_column(
        companies,
        "companies",
        "book_value",
        validator
    )

    check_numeric_column(
        companies,
        "companies",
        "roce_percentage",
        validator
    )

    check_numeric_column(
        companies,
        "companies",
        "roe_percentage",
        validator
    )

    # DQ-05
    check_company_name(
        companies,
        "companies",
        validator
    )

    results = validator.save()

    print("\nValidation Completed")
    print(f"Issues Found: {len(results)}")
    print("Output File: output/validation_failures.csv")


if __name__ == "__main__":
    main()