# This repository's settings. ./modules/repository has the rules every repository
# shares, and the default of each argument left out here.

module "crm-jobs" {
  source = "./modules/repository"

  name        = "crm-jobs"
  description = "A crm to help with my job hunt"

  has_projects = true

  # The checks a pull request waits for, by job name, besides those of the shared
  # workflows, which the module adds. "Python checks" is named until ci-python.yml is on main.
  required_checks = [
    "Python checks",
  ]
}
