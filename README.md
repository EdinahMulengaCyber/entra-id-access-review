# Microsoft Entra ID group membership review

**Should a marketing assistant keep access to a private group named Leadership?**

This read-only IAM lab follows that question from an employee profile to a decision a group owner can act on. It uses Microsoft Graph Explorer’s public sample tenant and a small Python script. All identities and groups are Microsoft sample data.

[Run the four queries](LAB.md) · [View all 17 memberships](memberships.csv) · [Inspect the comparison script](review.py)

## Findings

Alex Wilber is an enabled member account with the job title Marketing Assistant. The direct membership query returned 17 groups. A second query that also includes nested memberships returned the same 17 group IDs in a different order. **No additional groups appeared through nesting alone.**

| Group type | Groups | With `securityEnabled` set to true |
| --- | ---: | ---: |
| Microsoft 365 | 10 | 7 |
| Security | 1 | 1 |
| Distribution | 6 | 0 |
| **Total** | **17** | **8** |

A useful example is the pair **Sales and Marketing** and **sg-Sales and Marketing**. Both have the security flag set. The first has `Unified` in `groupTypes`, which identifies a Microsoft 365 group. The second is a security group with mail disabled. Counting every security flag as a separate security group would overstate the total.

## Review decision

**Leadership · Pending owner confirmation**

The [group record](04-leadership.jpg) shows a private Microsoft 365 group. Its description is simply “Leadership.” Alex is a direct member. The profile and group details leave the business reason for that membership open.

> Does Alex support a current Leadership project? If so, which resources does the work require, who approved membership and when should access be reviewed again?

Before recommending a change, check the group’s assigned resources, the current access request and the owner’s response. If access is still required, document the reason and next review date. If the owner confirms it is obsolete, open an approved removal request and verify the result afterward.

This review establishes group membership. It leaves application permissions, administrator roles and actual resource use unverified. No directory changes were made.

## Reproduce the result

The [walkthrough](LAB.md) works in a browser without signing in. Screenshots show the sample tenant and HTTP responses. Microsoft can refresh demo data, so a later run may show different names or counts.

To reproduce the recorded comparison offline, use Python 3.9 or later from the project folder. No packages, account or credentials are needed.

```bash
python review.py
python review.py --csv my-review.csv
```

On Windows, `py` also works when the Python launcher is installed. Use a fresh CSV filename for each run. The script keeps existing files intact.

The script filters direct memberships to group objects and compares their IDs with the full group list. It stops if Graph reports another page, the count disagrees with the records, an ID repeats, or a direct group is missing from the full list. [Direct IDs](direct.json) and [group properties](transitive.json) contain only the fields used for this sample.

## Evidence

| Check | What the screenshot shows |
| --- | --- |
| [1 · Account profile](01-profile.jpg) | Job title, department, account status and user type |
| [2 · Direct membership](02-direct.jpg) | The group object type and first result |
| [3 · Direct and nested membership](03-transitive.jpg) | The group count returned by Graph |
| [4 · Leadership](04-leadership.jpg) | Group classification and visibility |

## Microsoft documentation

[Graph Explorer](https://learn.microsoft.com/graph/graph-explorer/graph-explorer-overview) · [Direct memberships](https://learn.microsoft.com/graph/api/user-list-memberof?view=graph-rest-1.0) · [Transitive memberships](https://learn.microsoft.com/graph/api/user-list-transitivememberof?view=graph-rest-1.0) · [Group properties](https://learn.microsoft.com/graph/api/resources/group?view=graph-rest-1.0)
