# Design: orders

## Overview
We will ship the new orders thing fast. It is cheap enough and should be fine.

## Deploy
I changed the security group in the console and will write it down later. Engineers run the script by hand on the box. Every few months we do a big-bang release from the release train.

## Images
We deploy the latest image. Each environment builds on its own with npm install at deploy time.

## Access
Everyone has admin on the account. Root access for the contractors. The service uses password: hunter2-prod in the config.

## Rollback
If something breaks we will hotfix forward. Rollback is figure it out later.

## Monitoring
We will add monitoring after launch once we know what matters. Alerts later.

## Cost
Cost is fine. Toil is not measured, TBD.

## Questions
The owner for the queue is TODO. Does the team want a dashboard???
