# English-to-Spanish translation

`TranslationService` accepts a replaceable provider and returns a `TranslationResult` containing the source text, zero or more candidate translations, and an optional error. Provider failures are logged and returned to the caller; unknown words produce an empty candidate list. Successful and not-found results are cached in memory for the current process only.

The default provider uses the public MyMemory REST API over HTTPS. The word being translated is sent to that third-party service. Anonymous usage is limited to 5,000 characters per day by MyMemory; an account email increases the quota, but the application does not send or store one. Translation requires an internet connection, and rate limits or outages are reported in the result.
