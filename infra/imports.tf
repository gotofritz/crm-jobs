# What the repository already had on GitHub, adopted into Terraform's state by
# the first apply. After that, these blocks do nothing and can go.

import {
  to = module.crm-jobs.github_repository.this
  id = "crm-jobs"
}

import {
  to = module.crm-jobs.github_branch_default.this
  id = "crm-jobs"
}

import {
  to = module.crm-jobs.github_repository_ruleset.default_branch
  id = "crm-jobs:23728917"
}
