# m02.L1 The inertia tensor

## open | Introduction
[open.1 | normal | M&C Ch. 3, p. 67; §3.3.2, p. 80]
This lecture covers the inertia tensor, the quantity that relates the angular velocity of a rigid body to its angular momentum. It describes how the mass of a spacecraft is distributed. It is the first lecture of module two, which treats attitude dynamics, the motion under the action of torques.
[open.2 | normal | M&C §3.3.2, pp. 83–84, Eqs. (3.75) and (3.81); §3.3.6.1, p. 104]
The inertia tensor is an input to every dynamic analysis. The equation of motion contains it, and so does the rotational energy. The controller gains are proportional to it, the feedforward torque of a manoeuvre is computed with it, and the disturbance torque of the gravity gradient depends on the differences of its elements. In a simulation it is usually the first parameter that is entered.
[open.3 | normal | -]
The values change considerably during a mission. The satellite of this lecture carries one solar panel of twenty kilograms on a boom. When the panel is deployed, the largest moment of inertia increases from fifty-four to one hundred and forty-four kilogram metres squared. With unchanged controller gains, the natural frequency of the attitude loop drops by almost forty percent.
[open.4 | normal | - | pause]
We use the attitude matrix and the cross product matrix from module one. The bodies in this lecture are rigid. Flexible appendages and moving liquids need additional models, and the equation of motion itself is the subject of the next lecture.
[open.5 | normal | - | pause]
The lecture has eight sections. We derive the inertia tensor from the angular momentum, and we state the data that belong to every inertia matrix. The parallel axis theorem follows, and with it the inertia of a composite spacecraft. The next sections treat the change of frame, the principal axes, and their numerical computation. The last section covers the validity of mass property data.
[open.6 | key | -]
After this lecture you can compute the inertia tensor of a spacecraft from its components, transform it between frames, determine a principal axis frame, and review mass property data that another team delivers to you.

## mom | 1 · Angular momentum of a rigid body
[mom.1 | normal | M&C §3.3.1, p. 77, Eq. (3.51); p. 79, Eq. (3.56)]
We begin with the angular momentum. We divide the body into many mass elements. The angular momentum about the centre of mass is the sum over all elements of the position vector, crossed with mass times velocity. The positions are measured from the centre of mass, and the velocities relative to it.
[mom.2 | normal | M&C §3.3.2, p. 80, Eq. (3.62)]
In a rigid body all distances are constant. The velocity of each element relative to the centre of mass is therefore omega cross rho, where rho is the position vector of the element. The motion of the entire body is described by a single vector, the angular velocity.
[mom.3 | normal | M&C §3.3.2, p. 80, Eqs. (3.63) and (3.64)]
We insert this velocity. The double cross product is linear in omega, so omega can be taken out of the sum. What remains is a matrix that depends only on the masses and their positions. This matrix is the inertia tensor, and we write it as capital I.
[mom.4 | normal | M&C §3.3.2, p. 81, Eq. (3.66)]
The result is the central equation of this lecture. The angular momentum is the inertia tensor multiplied by the angular velocity. For translation, momentum and velocity are related by a scalar, the mass, and they are always parallel. For rotation the factor is a matrix, and the two vectors generally have different directions.
[mom.5 | normal | -]
A simple structure shows this effect. A light boom carries a mass of two kilograms at each end. It lies in the plane of the body axes one and two, and each mass is one metre from the centre along axis one and half a metre along axis two. The structure rotates about axis one with one radian per second.
[mom.6 | normal | M&C §3.3.1, p. 77, Eq. (3.51)]
The upper mass moves out of the plane towards the viewer, and the lower mass moves away. Each contribution to the angular momentum is perpendicular to the boom and to the velocity. The total angular momentum is therefore perpendicular to the boom, and the angle between it and the angular velocity is sixty-three degrees.
[mom.7 | normal | M&C §3.3.2, p. 81, Eq. (3.66)]
The inertia matrix contains this information column by column. The first column is the angular momentum for a unit rotation rate about axis one. In this example it is one, minus two, zero. The second column belongs to axis two and the third column to axis three. Only the rotation about axis three gives parallel vectors.
[mom.8 | key | M&C §3.3.2, p. 81, Eq. (3.66)]
Angular momentum is the inertia tensor multiplied by the angular velocity. In general the two vectors are not parallel, and this property is the origin of most effects in attitude dynamics.

## def | 2 · Elements and conventions
[def.1 | normal | M&C §3.3.2, p. 80, Eq. (3.64)]
We now write the tensor explicitly. For every mass element it contains the squared length of rho times the identity matrix, minus the outer product of rho with itself. For a continuous body the sum becomes an integral over the mass.
[def.2 | normal | M&C §3.3.2, p. 81, Eqs. (3.69a)–(3.69c)]
The diagonal elements are the moments of inertia. The first one is the sum of mass times the square of coordinate two plus the square of coordinate three. This is the squared distance from axis one. Because the distance enters squared, a light component on a long boom can contribute more than a heavy component near the centre.
[def.3 | normal | M&C §3.3.2, pp. 81–82, Eq. (3.69d)]
The elements beside the diagonal contain the product of two coordinates, with a negative sign. They vanish if the mass is distributed symmetrically with respect to the axes. The tensor is symmetric, so it has six independent elements, and these six numbers are what a mass property report contains.
[def.4 | normal | M&C §3.3.2, pp. 80–81, Eqs. (3.64) and (3.67)]
The six numbers are complete only with three further statements. The first is the reference point. Design software often uses the origin of the drawing, for example the centre of the separation plane. Attitude dynamics needs the inertia about the centre of mass, and the difference can be larger than the value itself.
[def.5 | normal | M&C §3.3.2, pp. 80–81]
The second statement is the frame. The same body has different elements in different axes. The structural model, the attitude control system and the payload often use different axis definitions, so a mass property report must name the frame and the document that defines it.
[def.6 | normal | M&C §3.3.2, p. 82, footnote 6]
The third statement is the sign convention. Some sources define the products of inertia as the elements beside the diagonal, others as their negatives. Both conventions are common in software and in reports. The textbook of this course explicitly warns about the differences in notation.
[def.7 | normal | -]
An error of this kind is difficult to detect. In our satellite a wrong sign of the products of inertia leaves the diagonal and all three principal moments unchanged. Only the principal axes are wrong, by twenty-six degrees. A review that compares moments of inertia alone doesn't reveal the error.
[def.8 | normal | -]
The units are easier to check. Many design programs work in millimetres. An inertia in kilogram millimetres squared is larger than the value in kilogram metres squared by a factor of one million. An order of magnitude estimate with the mass and the dimensions of the body reveals this immediately.
[def.9 | key | M&C §3.3.2, pp. 80–82]
An inertia matrix is defined only together with its reference point, its frame, its sign convention and its unit. All four belong in the interface document.

## shift | 3 · The parallel axis theorem
[shift.1 | normal | M&C §3.3.1, p. 79, Eq. (3.56)]
The inertia of a component is usually given about its own centre of mass. In the spacecraft the component is mounted at some distance from the common centre. The angular momentum about another point has two parts. One is the angular momentum of the component about its centre of mass, and the other is that of its total mass concentrated in this centre.
[shift.2 | normal | M&C §3.3.2, p. 81, Eq. (3.67)]
The same separation holds for the inertia, and it is called the parallel axis theorem. The inertia about a point O is the inertia about the centre of mass, plus a term with the total mass and the vector r between the two points. The axes of both frames are parallel, which gives the theorem its name.
[shift.3 | normal | M&C §3.3.2, p. 81, Eq. (3.67)]
The additional term has the same form as the definition, for a single mass element. The proof takes a few lines and uses the property that the first moment of mass about the centre of mass is zero. You carry it out in the lesson.
[shift.4 | normal | M&C §3.3.2, p. 81, Eq. (3.67)]
In many textbooks the theorem is written for one axis only, as mass times distance squared. The matrix form is more general. It also changes the products of inertia, as soon as the vector r has two components that differ from zero. An implementation with the scalar form alone loses these elements.
[shift.5 | normal | -]
As an example we take the solar panel. Its mass is twenty kilograms, and its own moment of inertia about axis one is one point six. In the deployed position its centre is two point four metres from the centre of the satellite body along axis two, and zero point six metres along axis three.
[shift.6 | normal | -]
The squared distance from axis one is six point one two square metres. Multiplied by the mass this gives one hundred and twenty-two, and together with the inertia of the panel itself one hundred and twenty-four kilogram metres squared. The panel's own inertia contributes about one percent. The mounting position is therefore more important than the details of the panel.
[shift.7 | normal | M&C §3.3.2, p. 81, Eq. (3.67)]
The diagonal elements of the additional term are never negative. Among all parallel axes, the axis through the centre of mass has the smallest moment of inertia. If a report gives a smaller value about the separation plane than about the centre of mass, one of the two is wrong.
[shift.8 | normal | M&C §3.3.2, p. 81, Eq. (3.67)]
The theorem always connects the centre of mass with another point. To convert an inertia from the separation plane to a point at the payload, two steps are necessary. First we subtract the term from the separation plane to the centre of mass, and then we add the term from the centre of mass to the payload.
[shift.9 | key | M&C §3.3.2, p. 81, Eq. (3.67)]
The parallel axis theorem adds the inertia of the total mass, concentrated in the centre of mass. One of the two points must always be the centre of mass.

## comp | 4 · Composite spacecraft
[comp.1 | normal | M&C §3.3.2, p. 81, Eq. (3.68)]
The mass properties of a spacecraft are computed from a list of its components. The list contains structure, electronics boxes, reaction wheels, sensors and tanks, each with its mass, its position and its own inertia. The method is the same for two components and for several hundred.
[comp.2 | normal | -]
Our satellite has two components. The satellite body, which is called the bus, has one hundred kilograms and the moments forty, thirty and thirty-five. The panel has twenty kilograms and the moments one point six, zero point two and one point eight. All axes are parallel, and the origin is the centre of the bus.
[comp.3 | normal | M&C §3.3.1, p. 78, Eq. (3.54)]
Step one is the common centre of mass, the mean of the positions weighted with the masses. The panel contributes one sixth of the total mass. The centre of mass therefore moves by one sixth of the distance, zero point four metres along axis two and zero point one metres along axis three.
[comp.4 | normal | M&C §3.3.2, p. 81, Eq. (3.68)]
Step two is the shift of every component to the common centre of mass. The panel is now two metres away along axis two and half a metre along axis three. The bus is shifted as well, by minus zero point four and minus zero point one metres. This contribution of the bus is often forgotten.
[comp.5 | normal | -]
Step three is the sum. For axis one we have forty from the bus and seventeen from its shift, one point six from the panel and eighty-five from its shift. The total is one hundred and forty-three point six. The panel has one sixth of the mass, but it causes sixty percent of this moment.
[comp.6 | normal | -]
The complete matrix contains a new element. The value in row two and column three is minus twenty-four, although both components have diagonal matrices. It results from the shift alone, because the panel is displaced along two axes at the same time.
[comp.7 | normal | M&C §3.3.2, p. 84, Eq. (3.81)]
This element has a direct consequence for the controller. We want to accelerate the satellite from rest about axis two, with zero point zero two degrees per second squared. This requires a torque of twelve point six millinewton metres about axis two. It also requires minus eight point four about axis three, which is two thirds of the first value.
[comp.8 | normal | -]
A controller that neglects the products of inertia commands only the first torque. The satellite then also accelerates about axis three, and the feedback has to remove an error that a correct feedforward would have avoided. The torque capacity of the actuators must be sufficient for both components.
[comp.9 | normal | -]
In the launch configuration the panel is folded against the bus. The largest moment is then fifty-four instead of one hundred and forty-four. The natural frequency of a controller with fixed gains is proportional to the inverse square root of the inertia. It falls to sixty-one percent of its original value, and the gains should be updated after deployment.
[comp.10 | key | M&C §3.3.1, p. 78, Eq. (3.54); §3.3.2, p. 81, Eq. (3.68)]
Express all components in common axes, compute the common centre of mass, shift every component to it, and add. Repeat this for every configuration of the mission.

## frame | 5 · Change of frame
[frame.1 | normal | -]
The previous section assumed parallel axes. A tilted panel or a reaction wheel in a pyramid arrangement is described in its own frame. Before the addition its inertia has to be transformed. The transformation of a vector needs one multiplication with the attitude matrix, whereas the transformation of a tensor needs two.
[frame.2 | normal | M&C §3.3.2, p. 81, Eq. (3.66)]
The derivation uses the equation for the angular momentum. In frame N we have H equals I times omega. We express H in frame B with the attitude matrix A B N, and we replace omega in N by the transposed attitude matrix times omega in B.
[frame.3 | normal | M&C §3.3.2, p. 81, Eq. (3.66)]
The matrix between H in B and omega in B is the inertia in frame B. It is the attitude matrix, multiplied by the inertia in N, multiplied by the transposed attitude matrix. The right factor transforms the input into frame N, and the left factor transforms the result back into frame B.
[frame.4 | normal | -]
As an example we take the principal moments ten, twenty and thirty, and a frame that is rotated by thirty degrees about axis one. The first moment remains ten. The other two become twenty-two point five and twenty-seven point five, and an element of four point three appears beside the diagonal.
[frame.5 | normal | M&C §2.1, pp. 19–20, Eq. (2.11c)]
Two properties are available as automatic tests. The trace, which is the sum of the diagonal elements, is the same in every frame, and here it is sixty. The eigenvalues are also unchanged. The third test is symmetry, because the transformation of a symmetric matrix gives a symmetric matrix.
[frame.6 | normal | -]
The typical implementation error is a missing second factor. The result then has the elements fifteen and minus ten in the two positions that should be equal. The test for symmetry detects this error. It doesn't detect an exchange of the attitude matrix and its transpose, which needs a comparison with a known case.
[frame.7 | key | M&C §3.3.2, p. 81, Eq. (3.66)]
The inertia tensor is transformed with the attitude matrix on the left and its transpose on the right. Symmetry, trace and eigenvalues are preserved.

## axes | 6 · Principal axes
[axes.1 | normal | M&C §3.3.2, p. 82, Eq. (3.70)]
If the products of inertia depend on the frame, the question is whether a frame exists in which they are zero. We look for directions in which angular momentum and angular velocity are parallel. The inertia tensor times the unit vector e must then be a multiple of e. This is an eigenvalue problem.
[axes.2 | normal | M&C §3.3.2, p. 82, Eq. (3.70)]
The inertia tensor is real and symmetric. Linear algebra guarantees that such a matrix has three real eigenvalues and three orthogonal eigenvectors. The eigenvectors are the principal axes, and the eigenvalues are the principal moments of inertia. This holds for every rigid body, independent of its shape.
[axes.3 | normal | -]
For our satellite we can follow the solution in the plane of the axes two and three. The plot shows the direction of the angular momentum as a function of the direction of the angular velocity. If omega points along axis two, the angular momentum points thirty-four degrees to the other side.
[axes.4 | normal | -]
The two directions agree at thirteen point two degrees and at one hundred and three point two degrees. The principal moments in these directions are thirty point six and one hundred and thirty-eight. The third principal axis is body axis one, with one hundred and forty-four kilogram metres squared.
[axes.5 | normal | M&C §3.3.2, p. 82, Eq. (3.71)]
In the principal axis frame P the inertia is a diagonal matrix. The attitude matrix A P B from the body frame to the principal frame contains the principal axes as rows. This follows from the first lecture of module one, because the rows of an attitude matrix are the axes of the target frame.
[axes.6 | normal | -]
In this course the principal moments are sorted in ascending order. The axis with the smallest moment is the minor axis, the axis with the largest moment is the major axis, and between them lies the intermediate axis. The next lecture shows that the stability of a rotation depends on this order.
[axes.7 | normal | M&C §3.3.3.1, p. 85]
The principal axes matter most for spinning spacecraft. A rotation about a principal axis is steady without torque. If this principal axis deviates from the pointing axis of the instrument, the pointing axis moves around a cone at the spin rate. Spinning spacecraft are therefore balanced on the ground with small masses.
[axes.8 | normal | M&C §3.3.2, p. 84]
For a simulation the transformation into principal axes is not necessary, because a computer can integrate the equations with the full matrix. The principal frame is mainly used for analysis. If you simulate in principal axes, the sensor and actuator directions must be transformed as well, and this is a frequent source of errors.
[axes.9 | key | M&C §3.3.2, pp. 82–83, Eq. (3.70)]
Every rigid body has three orthogonal principal axes. Angular momentum and angular velocity are parallel only for a rotation about one of them.

## num | 7 · Numerical computation of principal axes
[num.1 | normal | -]
In software the principal axes come from an eigenvalue function for symmetric matrices. Such a function is available in every numerical library. Its result satisfies the eigenvalue equation to machine precision, but three properties of the result need attention before it is used as an attitude matrix.
[num.2 | normal | M&C §3.3.2, p. 82, Eq. (3.71)]
The first property is the arrangement. The function returns the eigenvectors as the columns of a matrix. This matrix transforms from the principal frame to the body frame. The attitude matrix A P B that we defined before has the axes as rows, so it is the transpose of the returned matrix.
[num.3 | normal | M&C §2.8, p. 40; §2.4, p. 28]
The second property is the sign. If a vector is an eigenvector, its negative is an eigenvector as well, and the library chooses one of them. The three vectors can therefore form a left-handed frame. For our satellite this happens, and the determinant of the matrix is minus one.
[num.4 | normal | M&C §2.4, p. 28]
A matrix with the determinant minus one contains a reflection and isn't a rotation. A conversion to a quaternion then returns a wrong attitude, often without an error message. The function in the lesson has to return a right-handed frame, and finding a suitable correction is part of the exercise.
[num.5 | normal | M&C §3.3.2, p. 82; §3.3.3.1, p. 87]
The third property concerns equal moments. For a body with rotational symmetry the symmetry axis is a principal axis. The two moments across it are equal, and every pair of orthogonal directions in this plane is a valid pair of principal axes. Two libraries can return different axes, and both results are correct.
[num.6 | normal | Yu, Wang & Samworth 2014, Theorem 2]
Nearly equal moments cause a related problem. The rotation of the eigenvectors after a small change of the matrix is limited by a bound that is inversely proportional to the difference between the eigenvalues. If the difference is small, the principal axes react strongly to small errors in the mass data.
[num.7 | normal | -]
We compare two cases with the same error of one half in a product of inertia. If the first moment is one hundred and the second is one hundred and one, the principal axes rotate by more than twenty-two degrees. In our satellite the moments are far apart, and the axes rotate by only a quarter of a degree.
[num.8 | key | M&C §2.4, p. 28; §2.8, p. 40]
Check the arrangement of the eigenvectors, the determinant of the matrix, and the separation of the moments before you use computed principal axes.

## valid | 8 · Validity of mass property data
[valid.1 | normal | -]
Mass property data reach the attitude control team from other departments, and they pass through several files and conversions. A plausibility check at the interface is therefore worthwhile. Symmetry and positive moments are obvious conditions. A third condition is less known, and it follows directly from the definition.
[valid.2 | normal | M&C §3.3.2, p. 82, Eqs. (3.72a)–(3.72c)]
We write the principal moments as sums of squared coordinates. Moment one contains the coordinates two and three, moment two contains three and one, and moment three contains one and two. We add the moments one and two and subtract moment three.
[valid.3 | normal | M&C §3.3.2, p. 82, Eqs. (3.72a)–(3.72c) and (3.73)]
What remains is twice the sum of mass times coordinate three squared, and this can't be negative. Moment three is therefore never larger than the sum of the moments one and two. The same holds for every other order of the axes. The condition is called the triangle inequality.
[valid.4 | normal | -]
Suppose that a report gives the principal moments two, three and six. All values are positive, but two plus three is smaller than six. No rigid body can have these moments. The cause may be a unit, a typing error or a wrong reference, and the data have to go back to the supplier.
[valid.5 | normal | -]
For our deployed satellite the largest moment is one hundred and forty-four, and the sum of the other two is one hundred and sixty-nine. The condition is satisfied. The lesson asks why the test has to be applied to the principal moments and not to the diagonal of an arbitrary matrix.
[valid.6 | normal | M&C §3.3.2, p. 82, Eq. (3.73)]
The limit of the inequality has a physical meaning. The two sides are equal only if all mass lies in one plane. A large deployed solar array comes close to this case. Values close to the limit are therefore plausible for a flat structure, but not for a compact satellite body.
[valid.7 | normal | M&C §3.3.2, p. 81]
The values also have an uncertainty. They can be measured or computed from the component list, and propellant consumption and deployments change them in orbit. A controller should therefore be verified for a range of inertias, and not only for the nominal value. For our satellite an error of ten percent changes the natural frequency by about five percent.
[valid.8 | key | M&C §3.3.2, p. 82, Eq. (3.73)]
Test every inertia matrix for symmetry, positive principal moments and the triangle inequality, and state its uncertainty and the mission phase in which it is valid.

## recap | Summary
[recap.1 | normal | M&C §3.3.2, pp. 80–81, Eqs. (3.64) and (3.66)]
We summarise the results. The inertia tensor relates the angular velocity to the angular momentum. It is symmetric, and its elements depend on the reference point and on the frame.
[recap.2 | normal | M&C §3.3.2, p. 81, Eqs. (3.66)–(3.68)]
The parallel axis theorem shifts an inertia from the centre of mass to another point. The inertia of a spacecraft is the sum over its components, in common axes and about the common centre of mass. A change of frame needs the attitude matrix on both sides.
[recap.3 | normal | M&C §3.3.2, p. 82, Eqs. (3.70)–(3.73)]
In the principal axis frame the tensor is diagonal. The principal moments must satisfy the triangle inequality, and nearly equal moments make the axes sensitive to errors in the data.
[recap.4 | normal | -]
In the lesson you implement the functions for shift, composition, transformation and principal axes, and the automatic test compares them with a cloud of point masses. In the notebook you move the panel on its boom and observe the principal axes. Two derivations on paper treat a solid cylinder and a two by two block of the tensor.
[recap.5 | normal | -]
The next lecture derives the equation of motion. It relates the torque to the change of the angular momentum in a rotating frame, and it shows for which principal axes a rotation is stable.
