export const SPRINT_TRANSCRIPT = `Sara: Morning everyone. Sprint planning for the checkout work, and we have 90 minutes.
James: The checkout page loaded in 1.2 seconds on average last week, down from 2.4 seconds in October.
Sara: Good progress. We had 340 new signups yesterday, which is the highest single day this quarter.
Mei: The new pricing page went live on Monday and conversions are up 8 percent so far.
Sara: We will ship the new checkout flow on Tuesday and hold the homepage redesign until next sprint.
James: How long will the migration take if we move the whole database in one go?
Priya: About six hours of downtime if we do it in one go, or zero downtime if we run the dual-write for two weeks.
Sara: We decided to move the database to Postgres 16 before the end of the month, so let's plan the dual-write.
Tom: Do we know whether the client has approved the new designs yet?
Sara: Not yet, the client review is on Thursday.
James: Sara, can you send the updated contract to the client by Friday morning?
Mei: I will rewrite the onboarding emails before our next meeting on Monday.
James: Please review the pull request for the payment fix today so we can deploy tonight.
Sara: We agreed to freeze new features on Friday so the release candidate can be tested properly.
Tom: Can someone check why the nightly backup failed and report back tomorrow?
Priya: I will run the load test on Friday and post the results in the team channel.
James: James will book the venue for the workshop and confirm the numbers by Wednesday.
Mei: Mei will draft the release notes and share them in the channel by Thursday.
Sara: Our uptime for November was 99.95 percent, with one 22 minute outage on the 14th.
Tom: What happens if the payment provider goes down during the launch?
Priya: We processed 12,000 orders last week, which is 15 percent more than the week before.
Sara: The support queue is back to normal now, with 12 open tickets and none older than two days.
James: I will set up the staging environment for the new service by tomorrow afternoon.
Mei: Can you add the missing translations for the settings page before the release?
Tom: I will check the analytics for the new landing page and share the numbers next week.
Sara: We chose Stripe over the in-house billing system for the first version.
Priya: Is there a reason we cannot ship the mobile fix this week?
Sara: The mobile fix needs the app store review, so it ships next week at the earliest.
James: The team chose GitHub Actions for CI after the Jenkins server went down twice in a week.
Sara: Anything else? No? Then we are done, and the notes will be shared after the meeting.`;

export const INCIDENT_TRANSCRIPT = `Alex: Incident review for the checkout outage on Tuesday. The incident last week was caused by a bad config change, not a code bug.
Nadia: The API handled 2.1 million requests yesterday without any errors, so the service itself is healthy now.
Omar: What did the support team say about the refund complaints?
Nadia: Support logged 41 refund requests during the outage and 30 are already processed.
Alex: We decided that every config change will go through a second reviewer from now on.
Hana: Can anyone explain why the error rate spiked on Tuesday night?
Omar: The new rate limit was set to 100 requests a minute instead of 10,000, so legitimate checkouts were rejected.
Alex: I will write up the incident timeline and circulate it to the team tomorrow.
Nadia: Nadia will confirm the travel bookings for the conference by the end of the week, that is separate, sorry.
Hana: How many customers are affected by the outage in the EU region?
Omar: 1,240 customers in the EU region saw the error page, and 860 of them completed their order later.
Alex: The team decided to keep the monolith for now and split out the billing service only.
Nadia: Please update the status page with the maintenance window for Saturday night.
Omar: I will review the security scan results and fix the two high severity items by Monday.
Hana: Hana will check the accessibility of the new pages against the checklist by Wednesday.
Alex: When does the current contract with the vendor actually expire?
Nadia: The vendor contract runs until March, so we have time to renegotiate the support terms.
Omar: Could you prepare a one page summary of the pilot results for the steering group?
Alex: Yes, I will send the one page summary by Friday. The incident review will be blameless and the notes will be shared with the whole company.
Hana: Do we need approval from compliance before we collect that data?
Omar: Compliance already approved the error logs, but not the full request bodies, so we will stick to the logs.
Alex: We agreed to cap the beta at 200 users so support can keep up with feedback.
Nadia: The database is 68 percent full, so we have about six months before we need more storage.
Alex: Good. Next review is in two weeks, and the action items are due before then.`;

export const KICKOFF_TRANSCRIPT = `Emma: Welcome to the kickoff for the new mobile app. We have 1,400 paying customers and 9,200 on the free tier.
Lucas: The mobile app has a 4.7 star rating with 1,800 reviews on the app store, so the bar is high.
Emma: We will measure success by weekly active teams, not by total signups.
Lucas: How do we measure whether the new onboarding actually works?
Emma: Weekly active teams plus the trial conversion rate, which is 22 percent against an 18 percent target.
Mia: Can the mobile app work offline or does it need a connection at all times?
Lucas: Offline mode is planned for version 2.3, so the first release needs a connection.
Emma: We decided that the onboarding flow will ask for the company size on step two, not step one.
Noah: I will draft the job description for the support role and send it to HR tomorrow.
Mia: Mia will run the user interviews every fortnight with five customers each time.
Emma: Who owns the decision on the pricing change, product or sales?
Lucas: Product owns the pricing change, and sales gets a veto only if a top 10 customer objects.
Noah: Please test the new signup flow on iOS and Android and log any issues you find.
Emma: We chose the 9am slot for the all-hands because the Sydney team can still join.
Lucas: Lucas will talk to legal about the data clause and report back by next Tuesday.
Mia: What feedback did the pilot users give about the new dashboard?
Emma: The feedback survey got 214 responses, with the search feature the most requested.
Noah: Noah will prepare the demo script for the customer call on Thursday morning.
Emma: The design system now has 42 components and the docs cover all of them.
Lucas: Is the data in the demo environment real customer data or fake?
Emma: The demo data is fake and it will be reset every Sunday night.
Mia: Could you book a room for the planning session next week and send the invite?
Noah: I will book the room and send the invite by Friday.
Emma: We agreed to retire the legacy reporting tool at the end of the quarter.
Lucas: What is the deadline for the grant application this year?
Emma: The grant application closes on 30 January, so we have seven weeks.
Mia: Please archive the completed tickets and close the sprint board by end of day.
Emma: That is the kickoff done. The notes and the action items will be shared in the channel today.`;
