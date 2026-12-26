"""The muscles of a person, laid under the skin of any body.

A place is where a ray from the middle of a limb or the trunk comes out through the skin: which
limb, how far down it, and which way round, in degrees. 0 is ahead, 90 out to the side, 180 behind and
-90 in towards the middle. Then how far the muscle reaches along the skin and how thick it is, in
metres. For the trunk, `how far` is the height as a share of the way from the hips (0) to the throat (1).

The numbers were set from what is known of the anatomy of people, and by eye.
"""

# (name, kind, places). `trunk`, `upper` arm, `fore`arm, `thigh` and `shin`.
MUSCLES = [
    # --- The neck and the shoulders
    ("sternomastoid", "muscle", [("trunk", .93, 10, .010, .008), ("trunk", 1.02, 38, .013, .011), ("trunk", 1.12, 72, .014, .011), ("trunk", 1.18, 95, .010, .008)]),
    ("trapezius_top", "muscle", [("trunk", 1.12, 165, .020, .012), ("trunk", 1.02, 150, .032, .018), ("trunk", .95, 120, .036, .020), ("upper", -.10, 100, .022, .010)]),
    ("trapezius_mid", "sheet", [("trunk", .88, 178, .050, .006), ("trunk", .87, 160, .050, .009), ("trunk", .86, 146, .040, .007)]),
    ("trapezius_low", "sheet", [("trunk", .42, 179, .016, .004), ("trunk", .62, 172, .030, .007), ("trunk", .78, 158, .036, .007)]),
    ("deltoid_front", "muscle", [("upper", -.20, 25, .020, .010), ("upper", .06, 28, .032, .022), ("upper", .28, 45, .026, .018), ("upper", .52, 74, .012, .008)]),
    ("deltoid_side", "muscle", [("upper", -.12, 92, .018, .010), ("upper", .10, 88, .032, .024), ("upper", .30, 86, .028, .020), ("upper", .54, 82, .012, .008)]),
    ("deltoid_back", "muscle", [("upper", -.18, 165, .020, .010), ("upper", .06, 150, .032, .021), ("upper", .28, 124, .026, .017), ("upper", .52, 92, .011, .008)]),

    # --- The chest and the belly
    ("pectoralis_top", "muscle", [("trunk", .87, 8, .022, .012), ("trunk", .84, 26, .034, .020), ("upper", .10, -8, .026, .018), ("upper", .30, 28, .012, .009)]),
    ("pectoralis_mid", "muscle", [("trunk", .74, 6, .030, .013), ("trunk", .74, 26, .040, .024), ("trunk", .78, 44, .034, .022), ("upper", .30, 14, .012, .009)]),
    ("pectoralis_low", "muscle", [("trunk", .62, 8, .020, .009), ("trunk", .615, 28, .030, .018), ("trunk", .67, 46, .030, .020), ("upper", .32, 2, .012, .009)]),
    ("serratus_1", "muscle", [("trunk", .60, 88, .014, .006), ("trunk", .56, 72, .014, .008), ("trunk", .52, 60, .009, .005)]),
    ("serratus_2", "muscle", [("trunk", .53, 90, .014, .006), ("trunk", .49, 75, .014, .008), ("trunk", .45, 62, .009, .005)]),
    ("serratus_3", "muscle", [("trunk", .46, 92, .013, .006), ("trunk", .42, 78, .013, .007), ("trunk", .38, 66, .009, .005)]),
    ("rectus_1", "muscle", [("trunk", .555, 16, .020, .007), ("trunk", .50, 15, .032, .011), ("trunk", .45, 14, .022, .007)]),
    ("rectus_2", "muscle", [("trunk", .435, 14, .022, .007), ("trunk", .38, 14, .032, .012), ("trunk", .325, 14, .022, .007)]),
    ("rectus_3", "muscle", [("trunk", .31, 14, .022, .007), ("trunk", .25, 14, .031, .012), ("trunk", .195, 14, .022, .007)]),
    ("rectus_4", "muscle", [("trunk", .18, 14, .022, .008), ("trunk", .06, 13, .028, .011), ("trunk", -.06, 9, .016, .007)]),
    ("oblique", "muscle", [("trunk", .40, 62, .024, .007), ("trunk", .26, 66, .048, .013), ("trunk", .13, 66, .040, .012), ("trunk", .06, 52, .020, .006)]),

    # --- The back
    ("latissimus", "muscle", [("trunk", .16, 158, .024, .005), ("trunk", .34, 140, .052, .011), ("trunk", .52, 122, .052, .017), ("trunk", .64, 108, .034, .017), ("upper", .16, -135, .014, .010)]),
    ("teres", "muscle", [("trunk", .66, 138, .020, .010), ("trunk", .72, 126, .022, .014), ("upper", .10, -175, .016, .010)]),
    ("infraspinatus", "muscle", [("trunk", .76, 158, .026, .008), ("trunk", .79, 144, .032, .012), ("upper", -.04, 172, .016, .009)]),
    ("erector", "muscle", [("trunk", .02, 172, .018, .010), ("trunk", .20, 168, .024, .016), ("trunk", .42, 167, .023, .013), ("trunk", .66, 170, .018, .007)]),

    # --- The upper arm
    ("biceps", "muscle", [("upper", .22, 8, .014, .011), ("upper", .45, 4, .026, .020), ("upper", .66, 2, .029, .023), ("upper", .86, 0, .018, .015), ("fore", .08, 0, .008, .007)]),
    ("brachialis", "muscle", [("upper", .52, 66, .010, .008), ("upper", .72, 56, .017, .013), ("upper", .92, 38, .015, .010)]),
    ("triceps_side", "muscle", [("upper", .18, 140, .014, .010), ("upper", .36, 134, .025, .019), ("upper", .54, 136, .024, .017), ("upper", .78, 160, .012, .007)]),
    ("triceps_long", "muscle", [("upper", .10, -152, .014, .011), ("upper", .36, -156, .027, .021), ("upper", .58, -158, .025, .018), ("upper", .82, 180, .014, .008)]),

    # --- The forearm
    ("brachioradialis", "muscle", [("upper", .78, 78, .011, .008), ("upper", .98, 62, .018, .014), ("fore", .22, 48, .019, .015), ("fore", .50, 42, .010, .008), ("fore", .78, 40, .006, .004)]),
    ("extensor", "muscle", [("upper", .96, 104, .010, .008), ("fore", .16, 104, .019, .014), ("fore", .36, 108, .018, .012), ("fore", .66, 112, .010, .006)]),
    ("extensor_ulnaris", "muscle", [("fore", .04, 150, .010, .007), ("fore", .24, 150, .015, .010), ("fore", .48, 152, .012, .008), ("fore", .74, 154, .007, .004)]),
    ("flexor", "muscle", [("upper", .97, -66, .011, .008), ("fore", .18, -42, .021, .016), ("fore", .38, -26, .019, .013), ("fore", .70, -14, .009, .006)]),
    ("flexor_ulnaris", "muscle", [("fore", .02, -112, .010, .008), ("fore", .22, -100, .018, .014), ("fore", .46, -90, .014, .010), ("fore", .74, -78, .007, .005)]),

    # --- The seat and the thigh
    ("gluteus", "muscle", [("trunk", .10, 160, .036, .014), ("trunk", -.02, 148, .064, .036), ("thigh", .12, 142, .060, .034), ("thigh", .30, 104, .024, .010)]),
    ("gluteus_mid", "muscle", [("trunk", .16, 112, .030, .010), ("trunk", .06, 104, .042, .018), ("thigh", .04, 96, .024, .010)]),
    ("tensor", "muscle", [("trunk", .10, 62, .014, .008), ("thigh", .02, 60, .022, .014), ("thigh", .20, 74, .016, .009)]),
    ("rectus_thigh", "muscle", [("thigh", -.02, 32, .014, .010), ("thigh", .22, 14, .030, .021), ("thigh", .48, 6, .036, .025), ("thigh", .72, 2, .024, .015), ("thigh", .92, 2, .014, .008)]),
    ("vastus_side", "muscle", [("thigh", .12, 80, .020, .010), ("thigh", .38, 62, .042, .026), ("thigh", .64, 50, .036, .025), ("thigh", .84, 38, .020, .014), ("thigh", .95, 26, .010, .006)]),
    ("vastus_inside", "muscle", [("thigh", .42, -30, .018, .010), ("thigh", .64, -36, .032, .023), ("thigh", .80, -42, .031, .025), ("thigh", .93, -32, .014, .010)]),
    ("sartorius", "muscle", [("trunk", .08, 54, .010, .007), ("thigh", .10, 24, .014, .009), ("thigh", .34, -30, .016, .010), ("thigh", .62, -72, .015, .010), ("thigh", .92, -92, .012, .008), ("shin", .08, -62, .008, .005)]),
    ("adductor", "muscle", [("thigh", .04, -52, .022, .014), ("thigh", .20, -72, .040, .026), ("thigh", .42, -92, .030, .020), ("thigh", .62, -100, .014, .008)]),
    ("biceps_thigh", "muscle", [("thigh", .20, 168, .018, .012), ("thigh", .44, 154, .032, .024), ("thigh", .68, 144, .026, .020), ("thigh", .88, 132, .012, .010), ("shin", .05, 116, .008, .007)]),
    ("semitendinosus", "muscle", [("thigh", .20, -170, .018, .012), ("thigh", .44, -160, .032, .024), ("thigh", .68, -148, .025, .019), ("thigh", .90, -130, .011, .010), ("shin", .06, -98, .008, .006)]),

    # --- The shin
    ("gastrocnemius_side", "muscle", [("thigh", .95, 162, .013, .010), ("shin", .10, 154, .026, .019), ("shin", .24, 148, .029, .023), ("shin", .38, 152, .020, .014), ("shin", .52, 168, .010, .007)]),
    ("gastrocnemius_inside", "muscle", [("thigh", .95, -162, .013, .010), ("shin", .12, -148, .028, .021), ("shin", .28, -140, .031, .026), ("shin", .43, -146, .021, .016), ("shin", .56, -168, .010, .007)]),
    ("soleus", "muscle", [("shin", .22, 104, .012, .008), ("shin", .42, 116, .020, .013), ("shin", .60, 142, .016, .010), ("shin", .80, 176, .010, .008)]),
    ("tibialis", "muscle", [("shin", .06, 36, .013, .009), ("shin", .24, 28, .020, .015), ("shin", .44, 22, .017, .012), ("shin", .68, 8, .009, .007), ("shin", .90, -14, .006, .005)]),
    ("peroneus", "muscle", [("shin", .06, 80, .010, .007), ("shin", .24, 76, .015, .011), ("shin", .46, 84, .013, .009), ("shin", .72, 104, .008, .006)]),
]
