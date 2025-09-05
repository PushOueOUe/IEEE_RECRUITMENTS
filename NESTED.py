
cutoff_list = [("Pilani","B.E. Chemical ",247),("Pilani","B.E. Civil",238),("Pilani","B.E. Electrical & Electronics ",292),("Pilani","B.E. Mechanical",266)
,("Pilani","B.E. Computer Science",327),("Pilani","B.E. Electronics & Instrumentation",282),("Pilani","B.E. Electronics & Communication ",314)
,("Pilani"  ,"B.E. Manufacturing" ,243),("Pilani","B.E. Mathematics and Computing",318),("Pilani","B. Pharm ",165),("Pilani","M.Sc. Biological Sciences  ",236)
,("Pilani"  ,"M.Sc. Chemistry" ,241),("Pilani","M.Sc. Economics",271),("Pilani",  "  M.Sc. Mathematics" ,  256),("Pilani",  "  M.Sc Physics" ,  246),
("K K Birla Goa Campus","B.E. Chemical ",239),("K K Birla Goa Campus","B.E. Electrical & Electronics ",278),("K K Birla Goa Campus","B.E. Mechanical",254)
,("K K Birla Goa Campus","B.E. Computer Science",301),("K K Birla Goa Campus","B.E. Electronics & Instrumentation",270),("K K Birla Goa Campus","B.E. Electronics & Communication ",287)
,("K K Birla Goa Campus","B.E. Mathematics and Computing",295),("K K Birla Goa Campus","M.Sc. Biological Sciences  ",234)
,("K K Birla Goa Campus"  ,"M.Sc. Chemistry" ,236),("K K Birla Goa Campus","M.Sc. Economics",263),("K K Birla Goa Campus",  "  M.Sc. Mathematics" ,  249),("K K Birla Goa Campus",  "  M.Sc Physics" ,  248),
("Hyderabad","B.E. Chemical ",238),("Hyderabad","B.E. Civil",235),("Hyderabad","B.E. Electrical & Electronics ",275),("Hyderabad","B.E. Mechanical",251)
,("Hyderabad","B.E. Computer Science",298),("Hyderabad","B.E. Electronics & Instrumentation",270),("Hyderabad","B.E. Electronics & Communication ",284)
,("Hyderabad","B.E. Mathematics and Computing",293),("Hyderabad","B. Pharm ",161),("Hyderabad","M.Sc. Biological Sciences  ",234)
,("Hyderabad"  ,"M.Sc. Chemistry" ,235),("Hyderabad","M.Sc. Economics",261),("Hyderabad",  "  M.Sc. Mathematics" ,  247),("Hyderabad",  "  M.Sc Physics" ,  245)]

# Convert the list to the desired nested dictionary structure
nested = {}
for campus, program, cutoff in cutoff_list:
    # If this campus hasn't been added yet, initialize its dict
    if campus not in nested:
        nested[campus] = {}
    # Assign the cutoff to the program
    nested[campus][program] = cutoff

print("Nested dictionary of cutoffs:")
for campus, programs in nested.items():
    print(f"\n{campus}:")  # breaks line at each campus
    for program, cutoff in programs.items():
        print(f"  {program}:{cutoff}")

