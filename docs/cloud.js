/* The cloud account of this copy of Recall.

   Fill in the three values and every device needs only the access code (the password of that account) to get the bank,
   the pictures and the progress. Leave them empty and the app shows its full sign-in form instead.

   These three values are not secrets and may sit in a public page: nobody gets in with them without the access code.
   NEVER put a secret key (sb_secret_... or a "service_role" key) or the access code itself in this file. */
window.RECALL_CLOUD = {
  url: 'https://nojpnkttwpyapgvxwkwt.supabase.co',              // the project's address
  key: 'sb_publishable_sVNbMxdNTNil1zo6qVVU4Q_6f3DrEWU',       // the project's publishable key (not a secret key)
  email: 'sohabaida@gmail.com'                                  // the email of the one account in that project
};
