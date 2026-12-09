---
pageClass: book-chapter
outline: [2, 3]
---

# Chapter 14: Contributing Code

[Print edition, p. 297](/guide/VTKUsersGuide.pdf#page=311)

Suppose your application needs a filter that measures the distance from every point in a mesh to a landmark. You can prove the computation in an application first. To share it as a VTK filter, define what goes into each port, what comes out, and which parameters change the result. Those decisions give other developers a way to test the class and use it in a larger pipeline. [Implement the distance filter in Python](./visualization#writing-a-custom-filter)

## Give a class a public contract

Identify the most specific base class that still accepts the inputs you need. A polygonal filter that returns polygonal data can inherit from `vtkPolyDataAlgorithm`. State whether the class changes topology, adds attributes, accepts empty input or requires an active scalar array. Document any units on parameters and output arrays.

Changing a public parameter must invalidate the previous result. Standard VTK setter macros provide this behavior and check whether the value actually changed. A header for a filter that repeats a calculation a bounded number of times might contain this fragment:

```cpp
public:
  vtkSetClampMacro(NumberOfIterations, int, 1, 100);
  vtkGetMacro(NumberOfIterations, int);

protected:
  int NumberOfIterations = 1;
```

For a hand-written setter, call `this->Modified()` after changing the value. If a filter depends on a separate mutable object such as a plane, its modification time may also need to account for that object's `GetMTime()`. The pipeline uses these timestamps to decide which results it can reuse.

## Manage ownership and modules

Use `vtkNew<T>` for a local VTK object whose lifetime follows the enclosing scope. Use `vtkSmartPointer<T>` when you need to retain or share a reference. A pointer returned by a typical getter is borrowed. Keep its owner alive while you use it. A pipeline output port also lets a consumer retain its connection to a producer and request fresh results.

Place a new class beside other classes with similar responsibilities. In a VTK module, list the class with the other sources in its CMake configuration. Declare dependencies on other modules where their classes are used. Object factories can instantiate backend-specific subclasses through a common interface. Use that mechanism when runtime substitution is part of the design. [VTK module system](https://docs.vtk.org/en/latest/api/cmake/vtkModule.html)

## Make the change reviewable

For the distance filter, a mesh containing the points (0, 0, 0) and (3, 4, 0) gives two known distances from the origin. A small numerical test can check those values, the array association, and whether changing the landmark invalidates the old values. For a rendering change, a small scene and an image comparison can reveal differences a numerical test misses.

Work on a topic branch, build the affected modules, run their tests with CTest, and submit the branch as a merge request to the VTK GitLab project. Describe the behavior a user will see and identify the test that exercises it. [Contributor workflow](https://docs.vtk.org/en/latest/developers_guide/index.html) · [C++ coding conventions](https://docs.vtk.org/en/latest/developers_guide/coding_conventions.html)

<details>
<summary>Sections in the original print chapter</summary>

- [14.1 Coding Considerations (p. 297)](/guide/VTKUsersGuide.pdf#page=311)
- [14.2 Standard Methods: Creating and Deleting Objects (p. 300)](/guide/VTKUsersGuide.pdf#page=314)
- [14.3 Copying Objects and Protected Methods (p. 302)](/guide/VTKUsersGuide.pdf#page=316)
- [14.4 Using STL (p. 303)](/guide/VTKUsersGuide.pdf#page=317)
- [14.5 Managing Include Files (p. 304)](/guide/VTKUsersGuide.pdf#page=318)
- [14.6 Writing A VTK Class: An Overview (p. 305)](/guide/VTKUsersGuide.pdf#page=319)
- [14.7 Object Factories (p. 307)](/guide/VTKUsersGuide.pdf#page=321)
- [14.8 Kitware’s Quality Software Process (p. 312)](/guide/VTKUsersGuide.pdf#page=326)

</details>
