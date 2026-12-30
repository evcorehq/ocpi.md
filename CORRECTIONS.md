# Corrections

The EVRoaming Foundation corrected the text of these versions after their tags. The `OCPI*.md` files have the
text of the tags, so they do not have these corrections. The descriptions below are summaries: the commits are
the reference.

The list was made on 30 December 2026 from the release branches of [ocpi/ocpi](https://github.com/ocpi/ocpi).
Changes to a README are not in it.

## OCPI 2.1.1

Branch: [`release-2.1.1-bugfixes`](https://github.com/ocpi/ocpi/tree/release-2.1.1-bugfixes)

| Date | Chapter | Correction | Commit |
| --- | --- | --- | --- |
| 2023-08-03 | Locations | The PUT example of an EVSE uses `floor_level`. The tag has `floor`, which is not a field. | [`28ea453`](https://github.com/ocpi/ocpi/commit/28ea45329a50c3dbfd790505b97860854db1d4a6) |
| 2021-10-15 | Locations | The link of the EVSE field `images` leads to the Image class. | [`dded4c9`](https://github.com/ocpi/ocpi/commit/dded4c929c7917001a283f4902b0a9ab488380b2) |
| 2021-05-10 | CDRs | The response to a POST has `Location` as an HTTP header. The tag calls it a parameter. | [`685c87e`](https://github.com/ocpi/ocpi/commit/685c87e46ba7f55acc501252a498d1446d06a81c) |
| 2021-04-22 | CDRs | The CDR example loses a comma that made its JSON invalid. | [`437d6a6`](https://github.com/ocpi/ocpi/commit/437d6a65d3baefd47f872d8000061d91f99ed8b9) |
| 2020-02-12 | Locations, Tariffs | The regex of `period_begin` and `start_time` accepts 20:00 to 20:59. It is now `([0-1][0-9]\|2[0-3]):[0-5][0-9]`. | [`9d5425f`](https://github.com/ocpi/ocpi/commit/9d5425fb1b6c0823a7abde69012b021c9bb86ac9) |
| 2020-01-06 | Versions | The response is a list of Version objects. The tag shows a property `versions` that does not exist. | [`42dc5a2`](https://github.com/ocpi/ocpi/commit/42dc5a2b37f814c33aef04633b7f1bdac60a7c68) |
| 2019-09-08 | Tariffs | The regex of `start_time` no longer accepts hours above 23. Commit `9d5425f` corrects it again. | [`2e5604c`](https://github.com/ocpi/ocpi/commit/2e5604c7b0c075efbfc7c94584d7fb8cfff049b0) |
| 2019-09-08 | Locations | The regex of `period_begin` no longer accepts hours above 23. Commit `9d5425f` corrects it again. | [`0acc371`](https://github.com/ocpi/ocpi/commit/0acc3715eb1809259c089217688f7b3b69c91748) |
| 2019-07-31 | Locations | A typing error in the description of AdditionalGeoLocation. | [`353e02c`](https://github.com/ocpi/ocpi/commit/353e02cd3ff88a1861337d0e9727109d6eff1f8e) |
| 2019-07-31 | Locations | GeoLocation uses WGS 84. The tag says so only for AdditionalGeoLocation. | [`7e27608`](https://github.com/ocpi/ocpi/commit/7e27608f54cfb3168c3e4b3636a930fa6a18c49b) |

## OCPI 2.2.1

Branch: [`release-2.2.1-bugfixes`](https://github.com/ocpi/ocpi/tree/release-2.2.1-bugfixes)

| Date | Chapter | Correction | Commit |
| --- | --- | --- | --- |
| 2026-05-28 | CDRs | `PARKING_TIME` is the time in which the vehicle requests no power. The tag says the time not charging, which includes time in which the EVSE offers no energy. | [`ca8c04c`](https://github.com/ocpi/ocpi/commit/ca8c04c5c8cc10ad1be2a82f61b19377d98e2a67) |
| 2026-05-14 | CDRs | `plain_data` of SignedValue has a maximum length of 5000. The tag has 512. | [`4a91081`](https://github.com/ocpi/ocpi/commit/4a910818199953a844129a609144f19500d3eccc) |
| 2026-05-14 | Locations | `address` and `state` of Location have maximum lengths of 255 and 45. The tag has 45 and 20. | [`96baa5d`](https://github.com/ocpi/ocpi/commit/96baa5dddfcd44604c6a48348cae0ad95606757f) |
| 2026-05-14 | Locations | A note about the change of those two lengths. | [`70ad09f`](https://github.com/ocpi/ocpi/commit/70ad09fa2d15431ddac9881fe3e117fa171065ef) |
| 2025-09-21 | Tariffs | The amounts in a `step_size` example. The total is 0.73, not 0.80. | [`a57ecb6`](https://github.com/ocpi/ocpi/commit/a57ecb624fbe0f19537ac7956a11f3019a65018f) |
| 2025-06-05 | Transport and format | The rule against HTTP errors for valid requests applies only to senders that are authenticated and authorized. The tag contradicts the use of 401 and 403. | [`5dad8a7`](https://github.com/ocpi/ocpi/commit/5dad8a75fe858cd0851f612cce01476925ee6320) |
| 2024-11-07 | CDRs, Locations | Links to eMI3 documents that no longer exist lead to archive.org. | [`6674f04`](https://github.com/ocpi/ocpi/commit/6674f0432a44c1f131c978e5f7d9129f0084aaa5) |
| 2024-05-23 | Charging profiles | Text about `numberPhases` is removed. OCPI has no such field. | [`932957a`](https://github.com/ocpi/ocpi/commit/932957a84c1e9e5c238bab884dd662ccf1f048ec) |
| 2024-02-09 | Tariffs | A note that advises to set `step_size` to 1, because OCPI 3.0 does not have it. | [`89da7e0`](https://github.com/ocpi/ocpi/commit/89da7e036f00a6cc1788b3a53f247818bf602e59) |

## OCPI 2.3.0 Edition 2

Branch: [`2.3.0/release/core`](https://github.com/ocpi/ocpi/tree/2.3.0/release/core)

| Date | Chapter | Correction | Commit |
| --- | --- | --- | --- |
| 2026-07-16 | CDRs | The links to S.A.F.E. and to the OCMF format. | [`3c25ee2`](https://github.com/ocpi/ocpi/commit/3c25ee22f22d36c99db19bd33054b6b863fd3abc) |

## Payments

Branch: [`2.3.0/release/payments`](https://github.com/ocpi/ocpi/tree/2.3.0/release/payments)

| Date | Chapter | Correction | Commit |
| --- | --- | --- | --- |
| 2026-09-07 | Payments | Several defects. The module has one endpoint URL with the paths `/terminals` and `/financial-advice-confirmations`, where the tag has a URL for each. `terminal_id` is optional in an activation request, and `activate` is not a valid `terminal_id`. Read the commit for the complete change. | [`5a961c2`](https://github.com/ocpi/ocpi/commit/5a961c25a99d90695a9927ad35aba72beab06561) |

## Bookings

Branch: [`2.3.0/release/bookings`](https://github.com/ocpi/ocpi/tree/2.3.0/release/bookings)

This branch has a later version of the module, "Booking Module 1.1", and not single corrections.
[Compare it with the tag](https://github.com/ocpi/ocpi/compare/v2.3.0-bookings...2.3.0/release/bookings).
