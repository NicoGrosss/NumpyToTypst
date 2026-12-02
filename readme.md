# Numpy to Typst
This a python library allowing user to turn Numpy objects in Typst format and writing it into a .typst file. This allows for an easy representation of Numpy objects in reports.

## Usage
### Import
```python
import numpyToTypst as ntt
```
### Initialize
In order to save matrices, we have to initialize a numpyToTypst object, where we specify the output file name and optionally the matrix delimiter and number format.
```python
output = output.numpyToTypst(outputFile="output.typ", numberFormat="", delimiter="(")
```
- outputFile is a string representing the name of the outputfile. It should end in .typ
- numberFormat takes python number formats as arguments, e.g. numberFormat =".2f"
- delimiter takes a string as argument, specifying the type of brackets surrounding the matrix. Look at the typst documentation for all options

### Save objects
Once the initialization is completed, we can save objects.
```python
output.export_to_typst(np_object=some_np_object, name="nameInTypst")
```
- np_object support nd arrays with <= 2 dimensions as well as numerical types
- name is the name of the np object. It can only contain alphanumerical characters as well as underscores, all other characters will be disregarded. No duplicate names are allowed.
