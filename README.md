# Cloud storage guardrails

[![Lab checks](https://github.com/junaidnox/cloud-storage-guardrails/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/junaidnox/cloud-storage-guardrails/actions/workflows/checks.yml)

```mermaid
flowchart LR
    Snapshot --> Provider --> Baseline --> Decision
```

Can a team document how it prevents anonymous access across three clouds? This Python tool checks an offline JSON snapshot against a conservative local baseline. It requires no cloud credentials or third-party libraries.

## Try the review

Run from the repository root with Python 3.10 or newer.

```sh
python -m unittest -v
python audit.py examples/review.json
```

The [synthetic example](examples/review.json) returns exit code 1. The three examples show when to request more evidence or change a setting.

| Resource | Result | Decision |
| --- | --- | --- |
| AWS S3 / catalog-media | GAP | RestrictPublicBuckets is false. Check account-level controls and require all four bucket settings for this baseline. |
| Azure Blob / orderarchives | PASS | The account explicitly disables anonymous blob access. |
| Huawei Cloud OBS / invoice-backups | GAP | New public ACLs are blocked. Enable IgnorePublicAcls to disregard existing public grants as well. |

A gap identifies a setting that differs from the baseline. Actual anonymous access also depends on permissions and higher-level controls. This tool evaluates supplied fields only. It makes no network requests or changes to resources.

## Input contract

Provide an array of objects with `provider`, `resource` and a flat `settings` object. Use the example as a mapping guide and keep private snapshots under the ignored `local/` directory.

| Provider | Local control | Reference |
| --- | --- | --- |
| aws | BlockPublicAcls, IgnorePublicAcls, BlockPublicPolicy and RestrictPublicBuckets all true | [S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PublicAccessBlockConfiguration.html) |
| azure | allowBlobPublicAccess explicitly false | [Azure anonymous access](https://learn.microsoft.com/en-us/azure/storage/blobs/anonymous-read-access-prevent) |
| huawei | Same four local flags as the AWS row, each set to true | [OBS Block Public Access](https://support.huaweicloud.com/intl/en-us/usermanual-obs/obs_03_0739.html) |

Missing or invalid values require review. A known local gap takes precedence when another required field is missing. Exit codes are 0 for all controls passing, 1 for gaps or reviews, and 2 for malformed input or file errors.

## Reproduce a clean run

Copy the sample to a local file. Set AWS RestrictPublicBuckets and Huawei IgnorePublicAcls to true, then rerun the check. This exercise demonstrates how the decision changes when the evidence changes. The sample is fictional and contains no customer data.
