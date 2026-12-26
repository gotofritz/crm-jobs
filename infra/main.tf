# This repository's settings. ./modules/repository has the rules every repository
# shares, and the default of each argument left out here.

module "crm-jobs" {
  source = "./modules/repository"

  name        = "crm-jobs"
  description = "A crm to help with my job hunt"

  has_projects = true

  # The checks a pull request waits for, by job name. Rename a job here too, or
  # a pull request waits for a check that never reports.
  required_checks = [
    "qa (3.14)",
    "Conventional Commit title",
  ]
}
