1. The Dolly and Pedestal Sub-Assembly

This is the foundational structure that provides mobility and vertical support.

    Dolly Frame: A heavy-duty square or rectangular base frame.

    Casters: Dual-wheel heavy-duty caster assemblies at each corner for smooth tracking, likely with locking mechanisms.

    Tripod/Pedestal Legs: The rigid, angled support legs that mount directly to the dolly frame.

    Central Column/Hub: The main vertical support that connects the tripod legs to the pivot mechanism.

2. The Pivot Yoke (Fulcrum) Sub-Assembly

This is the critical load-bearing junction that allows the jib to pan and tilt. This area is a great candidate for topology optimization later on to minimize weight while maintaining absolute rigidity.

    U-Bracket/Yoke: The main fork that cradles the jib arm.

    Pan Axis (Azimuth): The rotating base plate and thrust bearings connecting the yoke to the tripod hub.

    Tilt Axis (Elevation): The horizontal shaft and bearings connecting the yoke to the main boom.

3. The Main Boom (Jib Arm) Sub-Assembly

This is the longest component and requires a balance of lightweight design and stiffness to prevent sagging.

    Main Extrusion/Truss: The central arm structure. In the video, this looks like a segmented, hollow structural profile (possibly hexagonal or rectangular with chamfered edges).

    Tensioning System: The overhead cables (stays), vertical standoff posts (kingposts), and turnbuckles used to pre-tension the arm and prevent deflection.

    Control Mounts: Brackets for mounting the operator's monitor and control box near the fulcrum.

4. The Counterweight Sub-Assembly

This section allows the operator to perfectly balance the moment of the jib.

    Weight Bar: The perpendicular rods used to hold standard gym weight plates.

    Sliding Mechanism: A carriage or rail system that allows the weights to be shifted forward or backward for fine-tuning the balance point.

5. The Camera Head and Leveling Sub-Assembly

This is the active end of the jib that holds the camera and keeps it oriented correctly.

    Pan-Tilt Gimbal: The motorized or manual head that holds the camera. If you plan to make this an active system later, this is where you would integrate motor drivers and sensor interfaces.

    Leveling Linkage: The crucial parallelogram cable system running parallel to the main boom. This connects a fixed point on the pivot yoke to the camera head, ensuring the camera remains level regardless of the boom's tilt angle.



**Master Skeletal Layout (Top-Level Planning)**

Before modeling detailed parts, establish a 2D layout sketch in the main assembly defining:

- **Tripod footprint and height:** Base width, apex height, center of gravity envelope.
    
- **Kinematic arm lengths:** Distance from fulcrum (pivot) to camera head ($L_{\text{front}}$) and fulcrum to counterweight ($L_{\text{rear}}$).
    
- **Parallelogram leveling geometry:** Parallel linkage offsets to ensure the camera platform maintains automatic mechanical leveling throughout pitch angles.
    

**Sub-Assembly Breakdown & Part Modeling Strategy**

**1. Dolly & Pedestal Sub-Assembly (Ground Base)**

- **Dolly Frame:** Model as a SolidWorks **Weldment** using standard rectangular or square structural tubing with corner gusset plates and mounting brackets.
    
- **Caster Units:** Dual-wheel assemblies with swivel bearings and brake plates. Keep these as independent sub-assemblies so they can rotate/mate realistically.
    
- **Tripod Struts & Spreader:** Three telescoping/braced legs with clamping collars. Model the lower feet as pivoting pads that bolt or pin into the dolly frame.
    
- **Tripod Crown / Base Plate:** The top rigid mounting plate that supports the main azimuth (pan) bearing. Leave flat mounting faces and standard bolt circles for future motorization.
    

**2. Pivot Yoke & Central Hub Sub-Assembly (Pan & Tilt Axes)**

- **Pan Bearing Hub:** Central spindle or slewing bearing housing connecting the tripod crown to the yoke. Model bearing bores for thrust and radial bearings.
    
- **Yoke Fork (U-Bracket):** Two heavy-duty side plates connected by a stiff cross-brace. Plan clearance for motor/pulley mounting brackets.
    
- **Tilt Pivot Shaft:** Precision horizontal shaft with bearing blocks (pillow blocks or flanged bearings) passing through the boom.
    
- **Kingpost / Mast Anchor:** Upright mast attached above the pivot to anchor the cable stays that support the long front boom.
    

**3. Modular Boom Arm Sub-Assembly (Structural Reach)**

- **Arm Segments:** In the footage, the arm uses a multi-facet, folded or octagonal sheet profile (or heavy box section). Model the rear section, center fulcrum section, and extending front sections as distinct modular components with internal/external sleeve plates and cross-bolt patterns.
    
- **Truss / Guy-Wire Cable Stays:** Mast spreaders, turnbuckles, and tension cables running along the top and sides of the boom to eliminate horizontal and vertical deflection.
    
- **Leveling Linkage:** The secondary parallel rod/cable system running parallel to the main boom from the stationary pivot yoke to the camera head plate.
    

**4. Counterweight Sub-Assembly (Moment Balance)**

- **Weight Carriage:** A clamped carriage structure that secures to the rear boom segment.
    
- **Barbell Spindles:** Threaded or smooth horizontal bars sized for standard Olympic/standard weight plates, complete with retaining collars.
    
- **Adjustment Mechanism:** Model slotted rails or a leadscrew channel along the rear boom so the weights can shift dynamically for balancing different camera payloads.
    

**5. Distal Camera Head & Leveling Cradle Sub-Assembly**

- **Leveling Cradle:** The mechanical end-effector bracket that receives the parallel leveling link and maintains horizontal orientation relative to ground.
    
- **2-Axis (Pan-Tilt) Gimbal Frame:** A U-arm gimbal bracket holding the camera baseplate. Leave designated mounting bosses for future pan and tilt drive motors.