# Local verification

Python 3.12.16 on Windows ran 6 tests. Bandit 1.8.6 reported zero medium or high severity findings across 2 Python files. The scan covers the Python sources listed below. Cloud configuration and live permissions require separate validation.

```text
test_azure_requires_explicit_boolean (test_audit.Guardrails.test_azure_requires_explicit_boolean) ... ok
test_complete_s3 (test_audit.Guardrails.test_complete_s3) ... ok
test_each_s3_flag_matters (test_audit.Guardrails.test_each_s3_flag_matters) ... ok
test_incomplete_s3 (test_audit.Guardrails.test_incomplete_s3) ... ok
test_malformed_input (test_audit.Guardrails.test_malformed_input) ... ok
test_obs_controls (test_audit.Guardrails.test_obs_controls) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.001s

OK
```

## Reproduce the scan

```sh
python -m pip install bandit==1.8.6
python -m bandit -ll audit.py test_audit.py
```
