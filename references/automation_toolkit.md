Note

Documentation for Substance Automation Toolkit is now included in the SAT package. You can access the documentation by opening html-doc.zip inside your downloaded SAT package.
sbsarchive

Content included in sbsarchive module:

Module sbsarchive aims to define SBSARObjects that are relative to a sbsar package, mostly SBSArchive and SBSARGlobalVar.
 class sbsarchive.sbsarchive.SBSARGlobalVar(aInputs=None)  

Bases: pysbs.common_interfaces.sbsarobject.SBSARObject

Class that contains information on a graph input as defined in a .sbsar file

Members:

        mInputs (list of SBSARInput): List of global variables used by the substance. 

 parse(aContext, aDirAbsPath, aSBSParser, aXmlNode)  

Parse recursively the given xml node to retrieve the content of the SBSObject.
Parameters:	

    aContext (Context) – execution context
    aDirAbsPath (str) – the absolute directory containing the current parsed package (.sbs file)
    aSBSParser (SBSParser) – the substance parser
    aXmlNode (xml.etree.ElementTree) – the xml node to parse 

 class sbsarchive.sbsarchive.SBSArchive(aContext, aFileAbsPath, aFormatVersion='', aCookerBuild='', aAsmUID='', aContent='', aGlobalVar=None, aGraphs=None, aMetaDataTree=None)  

Bases: pysbs.common_interfaces.sbsarobject.SBSARObject, pysbs.common_interfaces.package.Package, sbsarchive.sbsarmetadata.SBSARMetaDataObject

Class used to get information on a .sbsar file. It contains the full description of a substance archive, which correspond to the root node of the .sbsar file.

Members:

        mFormatVersion (str): version of the format
        mCookerBuild (str): build number of the Cooker
        mAsmUID (str): unique identifier of the .sbsasm file
        mContent (str): content type. Default to ‘full’
        mGlobalVar (SBSARGlobalVar): global variables used in the substance
        mGraphs (list of SBSARGraph): list of graphs
        mContext (Context): Execution context, with alias definition
        mFileAbsPath (str): Absolute path of the package
        mDirAbsPath (str): Absolute directory of the package 

 buildAbsPathFromRelToMePath(aRelPathFromPackage)  

Build a path starting from the current package absolute directory and complete it with the given relative path
Parameters:	aRelPathFromPackage (str) – The relative path from the current package
Returns:	The complete path, as a string
 computeUniqueIdentifier(aIdentifier, aSuffixId = 0)  

Check if the given identifier is already used and generate a unique identifier if necessary
Returns:	A unique identifier, which is either the given one or a new one with a suffix: identifier_id
 createMetaDataStr(aName, aValue)  
 createMetaDataUrl(aName, aResource)  
 deleteMetaData(aName)  
 enterSBSARManager()  
 extractSbsarMetaDataJson(aDestFolderPath, aNameToFind='metadata.json')  

Extract the metadata json file in the destFolderPath
Parameters:	

    sDestFolderPath – a directory path
    aNameToFind (str) – json file name present in sbsar, by default it’s metadata.json 

Returns:	

a complete file path
 extractSbsarMetaDataPack(aDestFolderPath)  

Extract all metadata resource files present in the sbsar.
Parameters:	aDestFolderPath (str) – a directory path
Returns:	a complete file path
 extractSbsarMetaDataResource(aDestFolderPath, aSbsarResourcePath)  

Extract a resource file present in the sbsar. The sbsar resource path is the sbsar relative path to the resource file.
Parameters:	

    aDestFolderPath (str) – a directory path
    aSbsarResourcePath (str) – sbsar relative path to the resource file, ex: “resources/1/untitled.blend” 

Returns:	

a complete file path
 generateThumbnail(aGraphIdentifier=None, replaceIfExists=False, saveArchiveAs=None)  

Generate a 512x512 icon and embeds it to the substance archive. Be sure to write the substance doc with doc.writeDoc() if you do some modifications on it. Use pysbs.batchtools so be sure to have setup correctly your system paths. The thumbnail generation is based on Usage output, if the graph has not the right Usages the thumbnail result can be unexpected.
Parameters:	

    aGraphIdentifier – the identifier of the graph to be thumbnail rendered, if None thumbnail will be generated for all the graph
    replaceIfExists – if a thumbnail already exits for this graph it will be replaced
    saveArchiveAs – save a sbsar copy, if None the current sbsar will be saved
    saveThumbnailAs – give a correct directory path to save the thumbnail somewhere otherwise thumbnail file will be deleted
    kwargs – arguments to pass to the batchtools.thumbnail.generate, quiet, aSize, aThumbnailSize… 

 getAllMetaData()  

Get all MetaData under dictionary form.
Returns:	dict
 getFirstSBSGraph()  

getSBSGraph(aGraphIdentifier) Get the first Graph object
Parameters:	aGraphIdentifier (str) – Identifier of the graph to get
Returns:	A Graph object, a string containing its pkg relative path
 getMetaData(aName)  

Get a MetaData by its name
Parameters:	aName (str) –
Returns:	SBSMetaDataTreeUrl or SBSMetaDataTreeStr
 getObjectFromInternalPath(aPath)  

Get the object pointed by the given path, which must reference the current package.
Parameters:	aPath (str) – the relative path, starting with ‘pkg:///’
Returns:	the pointed SBSARObject if found, None otherwise
 getSBSGraph(aGraphIdentifier)  

Get the SBSARGraph object with the given identifier.
Parameters:	aGraphIdentifier (str) – Identifier of the graph to get
Returns:	A SBSARGraph object
 getSBSGraphFromPkgUrl(aPkgUrl)  

Get the SBSARGraph object with the given package URL.
Parameters:	aPkgUrl (str) – The graph Url relatively to the package, in the format ‘pkg:///MyGraph’
Returns:	A SBSARGraph object
 getSBSGraphList()  

Get the list of all graphs defined in the .sbsar file
Returns:	A list of SBSARGraph object
 getSBSGraphPkgUrl(aGraph)  

Get the path of the given graph relatively to the current package (pkg:///…/aGraphIdentifier)
Parameters:	aGraph (A SBSGraph object) – Identifier of the graph to get
Returns:	A string containing the relative path from the root content to the given graph, None otherwise
 getSBSMetaDataTree()  

Get the SBSMetaDataTree structure.
Returns:	class .SBSMetaDataTree
 static isAPackage(aFilePath)  

Check if the given filename is a .sbs file or .sbsar file.
Parameters:	aFilePath (str) – Path of the package
Returns:	True if the given path ends with .sbs or .sbsar, False otherwise
 static isAnArchive(aFilePath)  

Check if the given filename is a .sbsar package or a .sbs package
Parameters:	aFilePath (str) – Path of the package
Returns:	True if the given path refers to an archive (.sbsar), False otherwise
 isInitialized()  

Check if the package is correctly initialized (parsed or well setup for future usage)
Returns:	True if the package is initialized, False otherwise
 parse(aContext, aDirAbsPath, aSBSParser, aXmlNode)  

Parse recursively the given xml node to retrieve the content of the SBSObject.
Parameters:	

    aContext (Context) – execution context
    aDirAbsPath (str) – the absolute directory containing the current parsed package (.sbs file)
    aSBSParser (SBSParser) – the substance parser
    aXmlNode (xml.etree.ElementTree) – the xml node to parse 

 parseDoc(aResolveDependencies = True)  

Parse the SBS File content
Returns:	True if succeed
 static removePackageExtension(aFilePath)  

Remove the package extension to the given path (.sbs or .sbsar)
Parameters:	aFilePath (str) – Path of the package
Returns:	The same path without the package extension
 setIcon(aIconAbsPath)  

Set the given image as the icon of the graph. The provided image won’t be re-sized to get a thumbnail, so we strongly recommend that you provide the path to a 128x128 image.
Parameters:	

    aIconAbsPath (str) – The absolute path of the image to set
    aGraphIdentifier (str) – the graph identifier to add the icon 

Returns:	

True if succeed False otherwise
 setInitialized()  

Set the package as initialized
 setMetaDataName(aMetadata, aName)  
 setMetaDataValue(aMetadata, aValue)  

 
Adobe, Inc.
Buy now
Setup and Getting Started | Substance 3D Automation ToolKit
Last updated on Sep 15, 2025
Substance 3D Automation Toolkit

Substance 3D Automation Toolkit
Open app

    Substance 3D home
    Home
    Setup and Getting Started
        Setup and Getting Started overview
        Compatibility
        Frequently asked Questions
        Known issues
        SAT Cookbook
        Use Pysbs in different python interpreter (maya, sd, blender...)
    Changelog overview

Note

Documentation for Substance Automation Toolkit is now included in the SAT package. You can access the documentation by opening html-doc.zip inside your downloaded SAT package.
Setup and Getting Started
Windows
Enterprise Admin Console

The package is a .zip archive that can be downloaded by your administrator via the Package > Tools section of the Admin Console.

This archive can be uncompressed anywhere however its location should be set as a value in the SAT_INSTALL_PATH environment variable.

It will use the pip package system for the python version that is in the path. For more control, you can look at the batch file and edit it to make sure the right python installation is used. This requires python and pip to be in your PATH environment variable. For more details around installing the python API refer to Getting started

In order to learn more about how to use the tools, visit the samples and integration page
MacOSX

By default the installed package will end up in
/Applications/Substance Automation Toolkit/

The example files will be in 
/Applications/Substance Automation Toolkit/samples

Since this is an read only location, you ideally want to copy them to your user directory and run them from there

In order to install the python package, refer to Getting started
Linux

The linux package is a tar.gz archive. You can unzip it wherever you find it convenient. Enter this new directory location as a value in the SAT_INSTALL_PATH environment variable.

The samples will be in the "samples" sub directory and the python api in the "Python API" subdirectory.

In order to install the python package, refer to Getting started
Custom installation

For any platform, it's possible to move the installation or extract the SAT package wherever you want. In this case, you must set the SAT install location with the SAT_INSTALL_PATH environment variable.

    Compatibility
    Frequently asked Questions
    Known issues
    SAT Cookbook
    Use Pysbs in different python interpreter (maya, sd, blender...)

Legacy substance3d

From legacy substance3d the package is an executable, .exe.

By default, the installer will install the batch tools and the python package to:
C:Program FilesAllegorithmicSubstance Automation Toolkit

The example files will be installed to
C:Users<User>DocumentsSubstance Automation Toolkit

In order to install the python package, run 
C:Program FilesAllegorithmicSubstance Automation ToolkitPython APIpysbs.<version>.bat
Avatar
Maurits Fehler
Manage account
Adobe for Enterprise
SURFspot Operational Console
Your plan includes the following apps and services
Illustrator
Adobe Dimension
Muse
...
Access your apps
Notes from Admin
De einddatum van jouw lidmaatschap is exact 1 jaar na de besteldatum. Let op: het is niet mogelijk om Creative Cloud bestanden te delen met andere gebruikers buiten de SURFspot Operational Console. The end date of your membership is exactly 1 year after the order date. Attention: it is not possible to share Creative Cloud files with other users outside of the SURFspot Operational Console

Legal Notices    |    Online Privacy Policy
Share this page

Was this page helpful?
Substance 3D Automation Toolkit
Substance 3D Automation Toolkit

    < Visit Adobe Help Center

    Get Started

Ask the Community

Post questions and get answers from experts.
Ask now
Contact Us

Expert support for your issues.
Start now
^ Back to top
For individuals & small business

    Creative AI
    Photography
    Design and illustration
    Video and animation
    PDF
    3D
    Elements Family
    Stock images and video
    View all products

For medium & large business

    Personalization at scale
    Content supply chain
    Unified customer experience
    Creativity and production
    B2B GTM orchestration
    View all products

For organizations

    Education
    Nonprofits
    Government

Support

    Help Center
    Download and install
    Adobe Community
    Adobe Learn
    Medium and large business support

Contact

    Request information

Adobe

    Log into your account
    About
    Careers
    Events
    Newsroom
    Corporate responsibility
    Investor Relations
    Supply chain
    Trust Center
    Integrity
    Adobe for All
    Adobe Blog

Featured products

    Acrobat Reader
    Firefly
    Adobe Express
    Photoshop

Change region

    Copyright © 2026 Adobe. All rights reserved./
    Privacy/
    Terms of Use/
    Cookie preferences/
    Do not sell or share my personal information/
    AdChoices

