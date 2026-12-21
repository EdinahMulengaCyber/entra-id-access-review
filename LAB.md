# Lab guide · Review a sample employee’s groups

**Goal** — Find out whether group nesting adds memberships for the sample employee. Then decide what evidence you need before recommending a change to a private group.

Open [Microsoft Graph Explorer](https://developer.microsoft.com/en-us/graph/graph-explorer). Leave it signed out and check that the top of the page says **Tenant Sample**. If it shows an organization, open the link in a private window and stay signed out.

Choose **GET** and **v1.0**. For each step, replace the address in the query box with the full line shown, select **Run query**, then read **Response preview**. Check for a new **200 OK** response and make sure the fields match the question. Keep the same sample account throughout.

## 1. Identify the employee

```text
https://graph.microsoft.com/v1.0/me?$select=displayName,jobTitle,department,accountEnabled,userType
```

In sample mode, `me` refers to the demo account. The `$select` option limits the response to the five fields needed here.

Record the name, job title and department. What do `accountEnabled` and `userType` tell you? Can they establish whether the employee recently signed in?

<details>
<summary>Compare with the recorded profile</summary>

Alex Wilber works in Marketing as a Marketing Assistant. The account is enabled and its type is Member. Establishing recent activity would require sign-in information.

![Microsoft sample profile for Alex Wilber](01-profile.jpg)

</details>

## 2. Collect direct memberships

```text
https://graph.microsoft.com/v1.0/me/memberOf
```

Each item under `value` represents a directory object. Find the entries with `@odata.type` equal to `#microsoft.graph.group`. Record each group’s `id` and `displayName`. Directory roles and administrative units can appear in this endpoint, so separate them from groups.

Find **Leadership** and save its group ID for step 4. Look for `@odata.nextLink`. If present, the response has additional pages. A single page cannot establish the full list.

<details>
<summary>See an example of a direct membership</summary>

The first group in this run was Sales and Marketing. The [direct snapshot](direct.json) retains only each object’s type and ID.

![Direct membership response showing the group object type](02-direct.jpg)

</details>

## 3. Check for membership through nested groups

In **Request Headers**, add `ConsistencyLevel` with the value `eventual` if it is missing. Alternatively, choose **Sample queries → Groups → all groups I belong to (direct or indirect membership) with count**. That preset supplies the header.

```text
https://graph.microsoft.com/v1.0/me/transitiveMemberOf/microsoft.graph.group?$count=true
```

This query includes direct groups and groups reached through other groups. Compare the IDs with step 2, even when both counts match. An ID found only in this response points to a membership path worth tracing. Check for additional pages again.

<details>
<summary>Compare the two lists</summary>

Graph returned 17 direct group IDs and 17 total group IDs. Every ID matched across the two lists. A group could still have more than one path to the account. No group depended solely on a nested path in these results.

![Microsoft Graph reports 17 groups for the sample account](03-transitive.jpg)

</details>

## 4. Investigate one membership

Use the group ID you found in step 2. The request below uses the recorded Leadership ID. If Microsoft has changed the sample data, replace the ID with the one from your own results.

```text
https://graph.microsoft.com/v1.0/groups/49819363-f6d9-42b5-a056-b38fe4210c46?$select=displayName,description,visibility,groupTypes,mailEnabled,securityEnabled
```

Check the group type, visibility and description. Draft a short ticket note with three parts.

1. Which membership did you verify?
2. What information is missing?
3. Who should confirm whether the employee still needs access?

<details>
<summary>See the group record and an example ticket note</summary>

Alex Wilber belongs directly to the private Leadership group. The directory gives no business reason for the assignment. Ask the group owner to confirm the current work, approval and review date. Leave membership unchanged while the review is open.

![Leadership is a private Microsoft 365 group](04-leadership.jpg)

</details>

## Check your work with Python

The included [CSV](memberships.csv) lets you inspect every group without running code. To compare another sample run, copy the complete JSON responses from steps 2 and 3 into two local files called `my-direct.json` and `my-transitive.json`. Use a plain text editor and save the files beside `review.py`. The script accepts one complete response per query.

```bash
python review.py --direct my-direct.json --transitive my-transitive.json --csv my-review.csv
```

The comparison uses IDs because two groups can share a name or appear in a different order. Check `Unified` first when classifying a group. A Microsoft 365 group may also have its security flag enabled.

**Practice challenge** — Compare Sales and Marketing with sg-Sales and Marketing. Which field distinguishes their group types? Explain why a group name alone would be a weak basis for removing access.

## Troubleshooting

- If a URL hint appears under the query, check the address and the actual HTTP response. The recorded sample returned HTTP 200 with the expected data despite an editor hint.
- If the count request fails, check the header in step 3 or use the built-in sample query.
- If the results change between runs, check the sample identity and rerun both membership queries. Keep a record of which set you compared.
- Use only the sample tenant for this exercise. Keep access tokens, real directory data, private email addresses and personal screenshots out of public repositories.
