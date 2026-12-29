#!/usr/bin/env bash
#SBATCH --job-name=research-job
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=00:30:00
#SBATCH --output=slurm-%j.out
#SBATCH --error=slurm-%j.err

set -euo pipefail
: "${SLURM_JOB_ID:?Submit this script with sbatch}"

if (( $# == 0 )); then
    printf 'Usage: sbatch job.sbatch <command> [arguments...]\n' >&2
    exit 2
fi

export OMP_NUM_THREADS="${OMP_NUM_THREADS:-${SLURM_CPUS_PER_TASK:-1}}"
exec "$@"
