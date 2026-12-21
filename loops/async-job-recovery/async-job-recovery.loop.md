# Async job recovery loop

Use this loop to recover the result of a generation that was submitted earlier. An offline fixture is included in `verify.py`.

## Goal

Deliver the terminal result for an existing job while keeping the original job identifier available for review and recovery.

## Trigger

Start on a resume request or a scheduled check for a saved job marked pending. Use the previously approved account and scope for the lookup.

## Discover

Load the provider, saved job ID, time budget and last observed state. Check the provider's published task states. If the ID is missing, surface the missing state for recovery before making a request.

## Act

Query the saved ID once per cycle. On a transient lookup failure, wait according to the provider's guidance within the deadline. For a missing ID or provider mismatch, ask the operator to recover the original request record.

## Verify

Require the reply to refer to the saved ID. While the state is pending, keep the job open. On a terminal state, report any delivered outputs and the failure status separately. Run `python3 loops/async-job-recovery/verify.py` to check the offline fixture.

## Persist

Record the job ID, last observed state and metadata for returned outputs. Persist the job before yielding the current cycle. Keep credentials and sensitive media out of the loop log.

## Exit

Finish on success, partial failure or failure. If the deadline or lookup budget is reached, retain the ID and return the latest status for the next run. There is no creation operation in this loop.

The fixture uses the state shapes documented for one hosted example. Other providers may use different states or return fields. The Ace Data Cloud team contributed the template and owns the linked first-party example.

[Async task contract and worked request](https://docs.acedata.cloud/en/concepts/async-tasks)
