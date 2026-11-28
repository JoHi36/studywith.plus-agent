---
name: lernpaket
description: Builds a learning package for studywith.plus from slides, PDFs, images, flashcards or notes and uploads it with the person's own login. Use when someone wants to learn their own material in studywith.plus, asks to "create a learning package" or "make cards from this PDF", wants a whole subject, or adds a new lecture to an existing package.
---

# Learning package for studywith.plus

The guide, the contract and an example come from the server, always as the app currently runs them. This skill only says how to begin.

1. Call the tool `guide` of the connector `studywith-plus` first and follow it. On the first call the person signs in to studywith.plus once and confirms "Verbinden".
2. Before uploading, check the package with `check_package` and show it to the person with `preview_package`, so they play through every fragment.
3. Upload only after their yes. A new chapter of the same subject becomes a new version of the same package; `list_packages` gives its `packageId`.

What the person uploads is theirs and stays in their personal space; they decide what to upload. Answer them in their own language.
