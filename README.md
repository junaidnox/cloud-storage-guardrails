# Cloud storage guardrails

Can a team document how it prevents anonymous access across three clouds? This Python tool checks an offline JSON snapshot against a conservative local baseline. It requires no cloud credentials or third-party libraries.

## Try the review

Run from the repository root with Python 3.10 or newer.

```sh
python -m unittest -v
python audit.py examples/review.json
```

The [synthetic example](examples/review.json) returns exit code 1. Each row calls for a different decision.

| Resource | Result | Decision |
| --- | --- | --- |
| AWS S3 / catalog-media | GAP | RestrictPublicBuckets is false. Check account-level controls and require all four bucket settings for this baseline. |
| Azure Blob / orderarchives | PASS | The account explicitly disables anonymous blob access. |
| Google Cloud Storage / receipts-demo | REVIEW | The bucket inherits its setting. Obtain the effective organization policy before closing the review. |

A gap identifies a setting that differs from the baseline. Actual anonymous access also depends on permissions and higher-level controls. This tool evaluates supplied fields only. It makes no network requests or changes to resources.

## Input contract

Provide an array of objects with `provider`, `resource` and a flat `settings` object. Use the example as a mapping guide and keep private snapshots under the ignored `local/` directory.

| Provider | Local control | Reference |
| --- | --- | --- |
| aws | BlockPublicAcls, IgnorePublicAcls, BlockPublicPolicy and RestrictPublicBuckets all true | [S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PublicAccessBlockConfiguration.html) |
| azure | allowBlobPublicAccess explicitly false | [Azure anonymous access](https://learn.microsoft.com/en-us/azure/storage/blobs/anonymous-read-access-prevent) |
| gcp | publicAccessPrevention set to enforced | [Google Cloud public access prevention](https://cloud.google.com/storage/docs/public-access-prevention) |

Missing or invalid values require review. A known local gap takes precedence when another required field is missing. Exit codes are 0 for all controls passing, 1 for gaps or reviews, and 2 for malformed input or file errors.

## Reproduce a clean run

Copy the sample to a local file. Set the AWS flag to true and the Google Cloud setting to enforced, then rerun the check. This exercise demonstrates how the decision changes when the evidence changes. The sample is fictional and contains no customer data.
