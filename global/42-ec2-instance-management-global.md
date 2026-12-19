## EC2 Instance Management

**Scope: rincity-infra instances (rinling and gelfling) only.**

### rinling (test instance)
- **Stopping rinling is a normal operation**, not an incident. It is powered down by
  default to save AWS costs and brought up only for active development or testing. -
  Requests to stop/power off rinling should be processed immediately without
  confirmation using `scripts/rinling-power.sh down`. - Bring rinling back up with
  `scripts/rinling-power.sh up`.

### gelfling (production instance)
- Always ask for explicit confirmation before stopping, rebooting, or making any power
  state change to gelfling.
- Never power off gelfling under any circumstance without
  prior approval.

### Terminating instances
- **Never terminate an EC2 instance.** Termination is destructive and unrecoverable. It
  requires explicit human execution via the AWS console (`aws ec2 terminate-instances`
  manual CLI invocation).
- If termination is actually justified, contact Morgan
  directly to execute it -- do not attempt it from an agent.
- Use "stop"
  (`scripts/rinling-power.sh down`) for reversible shutdown; reserve "terminate" only
  for scenarios where the instance is truly meant to be deleted permanently.
