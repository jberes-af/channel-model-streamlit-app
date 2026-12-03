# Repository instructions

## Python module path headers

The user requires the first physical line of every repository-owned Python
module, test, and script to be a repository-relative path comment in forward
slash form, for example `# src/main/main.py`. Apply this user-requested rule to
all new or modified first-party `.py` files. Keep it exact after moves or
renames. Formatters and refactors must retain the header.

Ordinary modules place the path comment first, before the module docstring;
preserve the docstring and keep any `from __future__` imports after it. For an
executable script with a shebang, keep the shebang first and put the path
comment second, and document that exception in the automated header check.
Keep encoding declarations within Python's valid first-two-line position.
Do not change required licenses. Exclude only generated, virtual-environment,
vendor, and version-control code from the repository check.
