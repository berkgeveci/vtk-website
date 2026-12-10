# Contributing to VTK

If you use VTK in a lab, a classroom, or an application, you probably have an example, a test case, or an explanation another user could use. VTK’s imaging tools, language wrappers, and teaching materials all grew through contributions like these. [Meet some of VTK’s contributors](/about/contributors)

## Share what you found

- **Report a reproducible problem.** Include the VTK version, operating system, smallest input or script that shows the problem, and the result you expected. For a rendering issue, a screenshot and the rendering backend help others compare what they see. [Search or file a VTK issue](https://gitlab.kitware.com/vtk/vtk/-/work_items)
- **Test a proposed fix.** If an open merge request affects a reader, filter, or platform you use, try it with your data. Tell the author which revision you tested and whether it fixes the original problem. A small input with a known result can become a regression test. [Open merge requests](https://gitlab.kitware.com/vtk/vtk/-/merge_requests) · [VTK regression testing](https://docs.vtk.org/en/latest/developers_guide/testing.html)
- **Answer a user’s question.** A short pipeline often explains more than a class name. For example, show which filter reads a point array and what would change if the values were attached to cells. If you solved your own question, add the working example to the original thread. [VTK Support on Discourse](https://discourse.vtk.org/c/support/6)

## Make a code or documentation change

For a larger API or design change, start with the workflow you want to support. A small example of the code you would like users to write gives others something concrete to review. [Discuss a design on Discourse](https://discourse.vtk.org/c/development/7)

1. Fork VTK on Kitware’s GitLab and follow the developer quick start to set up a local checkout.
2. Create a branch for the change. Include a regression test for a bug fix or new behavior where applicable, and update any documentation the change affects.
3. Run the relevant tests locally. Submit a merge request from your fork with the motivation, expected behavior, and how you tested it.
4. Follow the review and CI results in the merge request. If you use AI assistance, follow the project’s disclosure and review guidelines.

[Developer quick start](https://docs.vtk.org/en/latest/developers_guide/develop_quickstart.html) · [Git and merge-request workflow](https://docs.vtk.org/en/latest/developers_guide/git/develop.html) · [Contributing code in the User’s Guide](/guide/contributing-code) · [VTK AI policy](https://github.com/Kitware/VTK/blob/master/AI_POLICY.md)

## Improve an example

If a student gets stuck in a Learn VTK lesson, a corrected instruction or a sentence describing the expected output can help the next reader. Include the page and the step where the result differed. The Learn lessons and the online User’s Guide live in the website repository. [Website contribution instructions](https://github.com/Kitware/vtk-website/blob/HEAD/CONTRIBUTING.md)

The VTK Examples collection accepts merge requests in its own GitLab repository. Choose one technique, supply a small dataset you can share or generate the input in code, and explain what the reader should see. [Browse VTK Examples](https://examples.vtk.org/site/) · [Example author instructions](https://examples.vtk.org/site/Instructions/ForDevelopers/) · [VTK Examples source repository](https://gitlab.kitware.com/vtk/vtk-examples)
