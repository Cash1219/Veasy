import glob
import itertools
import shutil
import json
import os
import re


def createCharacter(characterList, dataDict, ModFile, language, CharacterLastName, CharacterFirstName):
    # 确保所有参数都有有效值
    if characterList is None:
        characterList = []
    if dataDict is None:
        dataDict = {}
    if ModFile is None:
        ModFile = ""
    if language is None:
        language = "simp_chinese"
    if CharacterLastName is None:
        CharacterLastName = ""
    if CharacterFirstName is None:
        CharacterFirstName = ""

    characterData = "\t\tcreate_character = {\n" + "\t\t\thistorical = yes\n"
    localisationData = ""
    index = 0
    firstNameCode = ""
    lastNameCode = ""
    portraitSetting = ""  # 肖像设定
    is_executive = False  # 新增：标记是否为企业家

    # 获取输出文件名
    output_character_file = ""
    output_localization_file = ""

    # 先获取输出文件名
    for data in characterList:
        if data is None:
            data = ""
        if index == 22:  # 角色文件名索引
            output_character_file = data or "default_characters"  # 确保有默认值
        if index == 23:  # 本地化文件名索引
            output_localization_file = data or "default_localization"  # 确保有默认值
        index += 1

    # 重置索引重新处理数据
    index = 0
    for data in characterList:
        # 确保data不是None
        if data is None:
            data = ""

        if index == 0:
            portraitSetting = data or ""  # 获取肖像设定
        if index == 1:
            portraitLabel = data or ""
            # 修改这里：如果肖像标签为空，使用英文姓氏+英文名字
            if portraitLabel == "":
                # 确保 CharacterLastName 和 CharacterFirstName 不为空
                # 注意：这里 CharacterLastName 参数实际上是英文姓氏
                # CharacterFirstName 参数实际上是英文名字
                safe_last_name = CharacterLastName or "default"
                safe_first_name = CharacterFirstName or "character"
                portraitLabel = f"{safe_last_name}_{safe_first_name}"
            # 根据肖像设定调用不同的函数
            if portraitSetting == "TOT":
                createCharacterInterface(portraitLabel, ModFile, "tot")
            elif portraitSetting and portraitSetting != "":  # 其他自定义肖像设定
                createCharacterInterface(portraitLabel, ModFile, portraitSetting.lower())
        if index == 2:
            safe_data = data or ""
            characterData += "\t\t\tfirst_name = \"" + safe_data + "\"\n"
            firstNameCode = str(safe_data).replace(" ", "_").replace("-", "_")

        if index == 3:
            safe_data = data or ""
            characterData += "\t\t\tlast_name = \"" + safe_data + "\"\n"
            lastNameCode = str(safe_data).replace(" ", "_").replace("-", "_")

        if index == 4:
            characterData += "\t\t\tbirth_date = 1816.1.1 \n"
            if data == '女':
                characterData += "\t\t\tfemale = yes\n"
        if index == 5:
            if data is None:
                data = []
            for status in data:
                # 检查是否为企业家
                if status == "企业家":
                    is_executive = True
                else:
                    keyData = find_key_in_dict(status, dataDict)
                    if keyData is not None:
                        characterData += f"\t\t\t{keyData} = yes\n"
        if index == 6:
            keyData = find_key_in_dict(data, dataDict)
            if keyData is not None:
                characterData += f"\t\t\tideology = {keyData}\n"
        if index == 7:
            keyData = find_key_in_dict(data, dataDict)
            if keyData is not None:
                characterData += f"\t\t\tinterest_group = {keyData}\n"
        if index == 8:
            keyData = find_key_in_dict(data, dataDict)
            if keyData is not None:
                characterData += f"\t\t\treligion = rel:{keyData}\n"
        if index == 9:
            keyData = find_key_in_dict(data, dataDict)
            if keyData is not None:
                characterData += f"\t\t\tculture = cu:{keyData}\n"
            characterData += "\t\t\ttraits = {\n"
            safe_portraitLabel = portraitLabel or "default"
            if portraitSetting == "TOT":
                characterData += f"\t\t\t\ttot_{safe_portraitLabel}_trait\n"
            elif portraitSetting and portraitSetting != "":
                characterData += f"\t\t\t\t{portraitSetting.lower()}_{safe_portraitLabel}_trait\n"
        if 9 < index <= 19:
            result = find_key_in_dict(data, dataDict)
            if result is not None:
                characterData += f"\t\t\t\t{result}\n"
        if index == 19:
            characterData += "\t\t\t}\n"

            # 新增：如果是企业家，添加executive_usage块
            if is_executive:
                characterData += "\n\t\t\texecutive_usage = {\n"
                characterData += "\t\t\t\tcountry_trigger = {\n"
                characterData += "\t\t\t\t\texists = c:XXX\n"
                characterData += "\t\t\t\t\tthis = c:XXX\n"
                characterData += "\t\t\t\t}\n"
                characterData += "\t\t\t\tcompany_trigger = {\n"
                characterData += "\t\t\t\t\tis_company_type = company_type:XXX\n"
                characterData += "\t\t\t\t}\n"
                characterData += "\t\t\t\tearliest_usage_date = 1836.1.1\n"
                characterData += "\t\t\t\tlatest_usage_date = 1936.1.1\n"
                characterData += "\t\t\t\tchance = 100\n"
                characterData += "\t\t\t}\n"

            characterData += "\t\t}\n"
        if index == 20:
            safe_firstNameCode = firstNameCode or "default_first"
            safe_data = data or ""
            localisationData += f" {safe_firstNameCode}: \"{safe_data}\"\n"
        if index == 21:
            safe_lastNameCode = lastNameCode or "default_last"
            safe_data = data or ""
            localisationData += f" {safe_lastNameCode}: \"{safe_data}\"\n"
            safe_portraitLabel = portraitLabel or "default"
            if portraitSetting == "TOT":
                localisationData += f" tot_{safe_portraitLabel}_trait: \"\"\n"
                localisationData += f" tot_{safe_portraitLabel}_trait_desc: \"\"\n\n"
            elif portraitSetting and portraitSetting != "":
                localisationData += f" {portraitSetting.lower()}_{safe_portraitLabel}_trait: \"\"\n"
                localisationData += f" {portraitSetting.lower()}_{safe_portraitLabel}_trait_desc: \"\"\n\n"
        if index == 22:
            # 确保目录存在
            character_dir = ModFile + r'\common\history\characters'
            if not os.path.exists(character_dir):
                os.makedirs(character_dir, exist_ok=True)

            # 确保文件名有效
            file_name = output_character_file or "default_characters"

            # TOT模式下使用.data后缀，其他模式使用.txt
            if portraitSetting == "TOT":
                file_extension = ".data"
            else:
                file_extension = ".txt"

            # 使用追加模式写入，这样多个角色可以写入同一个文件
            with open(os.path.join(character_dir, file_name + file_extension), 'a', encoding='utf-8-sig') as file:
                file.write(characterData)
        if index == 23:
            # 确保目录存在
            localization_dir = ModFile + r'\localization' + f'\\{language}'
            if not os.path.exists(localization_dir):
                os.makedirs(localization_dir, exist_ok=True)

            # 确保文件名有效
            file_name = output_localization_file or "default_localization"

            # TOT模式下使用.data后缀，其他模式使用.yml
            if portraitSetting == "TOT":
                file_extension = ".data"
                file_path = os.path.join(localization_dir, file_name + file_extension)
                with open(file_path, 'a', encoding='utf-8-sig') as file:
                    file.write(localisationData)
            else:
                file_extension = "_l_" + language + ".yml"
                file_path = os.path.join(localization_dir, file_name + file_extension)

                # 检查文件是否存在以及内容是否以 l_simp_chinese: 开头
                if os.path.exists(file_path):
                    with open(file_path, 'r', encoding='utf-8-sig') as file:
                        content = file.read()

                    # 如果文件内容不以 l_simp_chinese: 开头，则添加
                    if not content.strip().startswith('l_simp_chinese:'):
                        content = 'l_simp_chinese:' + content

                    # 添加新的本地化数据
                    content += localisationData

                    # 写回文件
                    with open(file_path, 'w', encoding='utf-8-sig') as file:
                        file.write(content)
                else:
                    # 文件不存在，创建新文件并添加 l_simp_chinese: 开头
                    with open(file_path, 'w', encoding='utf-8-sig') as file:
                        file.write('l_simp_chinese:' + localisationData)
        index += 1


def createCharacterInterface(interfaceLabel, ModFile, prefix="tot"):
    """
    创建角色肖像接口
    prefix: 前缀，TOT使用"tot"，其他自定义使用输入的内容
    interfaceLabel: 角色特定的标签，通常是角色的英文姓氏或自定义标签
    """
    # 确保参数不为None
    if interfaceLabel is None:
        interfaceLabel = "default"
    if prefix is None:
        prefix = "tot"

    # =============================================写入角色特质=============================================#
    characterTraits = f"\n{prefix}_{interfaceLabel}_trait = {{\n\ttype = personality\n\ttexture = \""
    characterTraits += "gfx/interface/icons/character_trait_icons/direct.dds\"\n\tpossible = { always = no }\n\n"
    characterTraits += "\tcharacter_modifier = {\n\t\tcharacter_popularity_add = 25\n\t\tcharacter_health_add = 0.2\n\t}\n\n\tweight = 1\n\tvalue = 1\n}"

    # 确保目录存在
    traits_dir = ModFile + r'\common\character_traits'
    if not os.path.exists(traits_dir):
        os.makedirs(traits_dir, exist_ok=True)

    # 修复：TOT模式下使用固定文件名
    if prefix == "tot":
        trait_filename = "TOT_characters.data"  # TOT模式下固定文件名，改为.data
    else:
        trait_filename = f"{prefix}_character_traits.txt"

    with open(os.path.join(traits_dir, trait_filename), 'a', encoding='utf-8-sig') as file:
        file.write(characterTraits)

    # =============================================写入基因=============================================#
    # 修复：TOT模式下使用固定文件名
    if prefix == "tot":
        gene_filename = "tot_genes_special_accessories_misc.txt"  # TOT模式下固定文件名
    else:
        gene_filename = f"{prefix}_genes.txt"

    gene_dir = ModFile + r'\common\genes'
    gene_file_path = os.path.join(gene_dir, gene_filename)

    if os.path.exists(gene_file_path):
        with open(gene_file_path, encoding='utf-8-sig') as file:
            lines = file.readlines()
            lastIndexLine = None
            for i, line in enumerate(lines):
                if "index" in line:
                    lastIndexLine = i + 1
            if lastIndexLine:
                indexLine = lines[lastIndexLine - 1]
                match = re.search(r'\d+', str(indexLine))
                if match:
                    index = int(match.group())
                geneData = f"\t\t{prefix}_prophet_{interfaceLabel} = {{\n\t\t\tindex = {str(index + 1)}\n\t\t\tmale = {{ 1 = {prefix}_prophet_{interfaceLabel} }}\n\t\t\tfemale = {{ 1 = {prefix}_prophet_{interfaceLabel} }}"
                geneData += "\n\t\t\tboy = male\n\t\t\tgirl = female\n\t\t}\n"
                lines.insert(lastIndexLine + 5, geneData)

        with open(gene_file_path, 'w', encoding='utf-8-sig') as file:
            file.writelines(lines)
    else:
        # 如果文件不存在，创建新的基因文件
        geneData = f"{prefix}_genes = {{\n\t{prefix}_props_1 = {{\n\t\tindex = 1\n\t\t{prefix}_prophet_{interfaceLabel} = {{\n\t\t\tindex = 1\n\t\t\tmale = {{ 1 = {prefix}_prophet_{interfaceLabel} }}\n\t\t\tfemale = {{ 1 = {prefix}_prophet_{interfaceLabel} }}\n\t\t\tboy = male\n\t\t\tgirl = female\n\t\t}}\n\t}}\n}}"
        if not os.path.exists(gene_dir):
            os.makedirs(gene_dir, exist_ok=True)
        with open(gene_file_path, 'w', encoding='utf-8-sig') as file:
            file.write(geneData)

    # =============================================写入模型资源=============================================#

    # 修复：使用 prefix 作为模型文件夹名
    model_folder = prefix or "default"
    model_dir = ModFile + rf'\gfx\models\props\{model_folder}'
    if not os.path.exists(model_dir):
        os.makedirs(model_dir, exist_ok=True)
        # 修复：TOT模式下使用固定文件名
    if prefix == "tot":
        asset_filename = "tot_prophet_anime.asset"  # TOT模式下固定文件名
        model_dir = ModFile + rf'\gfx\models\props\anime'
    else:
        asset_filename = f"{prefix}_prophet.asset"

    assetData = f"\npdxmesh = {{\n\tname = \"{prefix}_prophet_{interfaceLabel}_mesh\"\n\t"
    assetData += "file = \"hm_prophet.mesh\"\n\tscale = 1.5\n\tmeshsettings = {\n\t\tname = \"prophet_shieldShape\"\n\t\t"
    assetData += f"index = 0\n\t\ttexture_diffuse = \"{prefix}_prophet_{interfaceLabel}_diffuse.dds\"\n\t\t"
    assetData += f"texture_specular = \"{prefix}_prophet_{interfaceLabel}_diffuse.dds\"\n\t\t"
    assetData += "shader = \"portrait_attachment_alpha_to_coverage\"\n\t\tshader_file = \"gfx/hmportrait.shader\"\n\t}\n}\n"
    assetData += f"entity = {{\n\tname = \"{prefix}_prophet_{interfaceLabel}_entity\"\n\t"
    assetData += f"pdxmesh = \"{prefix}_prophet_{interfaceLabel}_mesh\"\n}}"

    with open(os.path.join(model_dir, asset_filename), 'a', encoding='utf-8-sig') as file:
        file.write(assetData)

    # =============================================写入脚本触发器=============================================#
    # 修复：TOT模式下使用固定文件名
    if prefix == "tot":
        trigger_file_path = ModFile + r'\common\scripted_triggers\tot_character.txt'
    else:
        trigger_file_path = ModFile + rf'\common\scripted_triggers\{prefix}_character.txt'

    if os.path.exists(trigger_file_path):
        with open(trigger_file_path, 'r', encoding='utf-8-sig') as file:
            code = file.read()
            lines = code.splitlines()

        insert_line = find_last_line_number(code, "has_trait")
        if insert_line is not None and insert_line < len(lines):
            lines.insert(insert_line, f"\t\t\thas_trait = {prefix}_{interfaceLabel}_trait\n")

        with open(trigger_file_path, 'w', encoding='utf-8-sig') as file:
            file.write('\n'.join(lines))

    # =============================================写入配件=============================================#
    accessories_dir = ModFile + r'\gfx\portraits\accessories'
    if not os.path.exists(accessories_dir):
        os.makedirs(accessories_dir, exist_ok=True)

    # 修复：TOT模式下使用固定文件名
    if prefix == "tot":
        accessories_filename = "tot_props.txt"  # TOT模式下固定文件名
    else:
        accessories_filename = f"{prefix}_accessories.txt"

    accessoriesData = f"\n{prefix}_prophet_{interfaceLabel} = {{ entity = {{ required_tags = \"\" shared_pose_entity = head entity = \"{prefix}_prophet_{interfaceLabel}_entity\" }} }}"
    with open(os.path.join(accessories_dir, accessories_filename), 'a', encoding='utf-8-sig') as file:
        file.write(accessoriesData)

    # =============================================写入肖像修饰符=============================================#
    # 修复：TOT模式下使用固定文件名 - 改为tot_portrait.txt
    if prefix == "tot":
        portrait_filename = "tot_portrait.txt"  # TOT模式下固定文件名，改为tot_portrait.txt
    else:
        portrait_filename = f"{prefix}_portrait_modifiers.txt"

    portrait_dir = ModFile + r'\gfx\portraits\portrait_modifiers'
    portrait_file_path = os.path.join(portrait_dir, portrait_filename)

    if os.path.exists(portrait_file_path):
        with open(portrait_file_path, 'r', encoding='utf-8-sig') as file:
            lines = file.readlines()

        portraitData = f"\tjust_{interfaceLabel} = {{\n\t\tdna_modifiers = {{\n\t\t\taccessory = {{\n\t\t\t\tmode = replace\n\t\t\t\t"
        portraitData += f"gene = {prefix}props_1\n\t\t\t\ttemplate = {prefix}_prophet_{interfaceLabel}\n\t\t\t\tvalue = 0.5\n\t\t\t"
        portraitData += "}\n\t\t}\n\t\tweight = {\n\t\t\tbase = 0\n\t\t\tmodifier = {\n\t\t\t\tadd = 100\n\t\t\t\tno_portrait_trigger = yes\n\t\t\t\t"
        portraitData += "exists = scope:character\n\t\t\t\tscope:character = {\n\t\t\thas_trait = " + f"{prefix}_{interfaceLabel}_trait\n\t\t\t\t"
        portraitData += "}\n\t\t\t}\n\t\t}\n\t}\n"
        lines.insert(-1, portraitData)

        with open(portrait_file_path, 'w', encoding='utf-8-sig') as file:
            file.writelines(lines)
    else:
        # 如果文件不存在，创建新的肖像修饰符文件
        portraitData = f"{prefix}_portrait_modifiers = {{\n\tjust_{interfaceLabel} = {{\n\t\tdna_modifiers = {{\n\t\t\taccessory = {{\n\t\t\t\tmode = replace\n\t\t\t\t"
        portraitData += f"gene = {prefix}props_1\n\t\t\t\ttemplate = {prefix}_prophet_{interfaceLabel}\n\t\t\t\tvalue = 0.5\n\t\t\t"
        portraitData += "}\n\t\t}\n\t\tweight = {\n\t\t\tbase = 0\n\t\t\tmodifier = {\n\t\t\t\tadd = 10000\n\t\t\t\tno_portrait_trigger = yes\n\t\t\t\t"
        portraitData += "exists = scope:character\n\t\t\t\tscope:character = {\n\t\t\thas_trait = " + f"{prefix}_{interfaceLabel}_trait\n\t\t\t\t"
        portraitData += "}\n\t\t\t}\n\t\t}\n\t}\n}}"
        if not os.path.exists(portrait_dir):
            os.makedirs(portrait_dir, exist_ok=True)
        with open(portrait_file_path, 'w', encoding='utf-8-sig') as file:
            file.write(portraitData)

    # 复制DDS文件 - 修改源文件路径
    if prefix == "tot":
        # TOT模式下使用特定的demo.dds路径
        folder_path = ModFile + r'/gfx/models/props/anime'
    else:
        folder_path = ModFile + rf'/gfx/models/props/{model_folder}'

    source_file = 'demo.dds'
    destination_file = f'{prefix}_prophet_{interfaceLabel}_diffuse.dds'
    source_path = os.path.join(folder_path, source_file)
    destination_path = os.path.join(folder_path, destination_file)

    if os.path.exists(source_path):
        shutil.copy(source_path, destination_path)
        print(f"文件已复制并重命名为: {destination_file}")
    else:
        print(f"源文件 {source_file} 不存在！路径: {source_path}")


# 保留原有的TOT函数，但改为调用通用函数
def createCharacterInterface_original(TotInterfaceLabel, ModFile):
    """原有的TOT函数，现在调用通用函数"""
    createCharacterInterface(TotInterfaceLabel, ModFile, "tot")


def createARKCharacter(ARKInterfaceLabel, ModFile):
    """原有的ARK函数，现在调用通用函数"""
    createCharacterInterface(ARKInterfaceLabel, ModFile, "ark")


def find_last_line_number(code, trait):
    lines = code.split('\n')
    last_line_number = None
    for i, line in enumerate(lines[::-1]):
        if trait in line:
            last_line_number = len(lines) - i
            break
    return last_line_number


def find_key_in_dict(value, dictionary):
    if dictionary is None:
        return None
    for key, val in dictionary.items():
        if isinstance(val, dict):
            inner_key = find_key_in_dict(value, val)
            if inner_key:
                return inner_key
        elif val == value:
            return key
    return None


def find_files(folder_path, target_ext):
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.endswith(target_ext):
                file_path = os.path.join(root, file)
                yield file_path


def createIdeology(ideoList, lawEvaluateList, dataDict, ModFile, language, fileName, localizationName):
    # 确保所有参数都有有效值
    if ideoList is None:
        ideoList = []
    if lawEvaluateList is None:
        lawEvaluateList = []
    if dataDict is None:
        dataDict = {}
    if ModFile is None:
        ModFile = ""
    if language is None:
        language = "simp_chinese"
    if fileName is None:
        fileName = "default_ideology"
    if localizationName is None:
        localizationName = "default_ideology_localization"

    content = ""
    index = 0
    localisation = ""

    for ideoData in ideoList:
        if ideoData is None:
            ideoData = ""
        if index == 0:
            content = f"{ideoData} = "
            content += "{\n\ticon = " + r"gfx/interface/icons/ideology_icons/ideology_leader/ideology_leader_traditionalist.dds" + "\n"
        if index == 1 and ideoData == '角色':
            content += "\n\tcharacter_ideology = yes\n"
        if index == 2:
            safe_ideo_code = ideoList[0] if ideoList and ideoList[0] else "default"
            localisation = f"{safe_ideo_code}: \"{ideoData}\"\n"
        if index == 3:
            safe_ideo_code = ideoList[0] if ideoList and ideoList[0] else "default"
            localisation += f" {safe_ideo_code}_desc: \"{ideoData}\"\n"
        index += 1

    # 修复：使用正确的分组逻辑
    law_groups = {}
    for lawEvaluate in lawEvaluateList:
        if lawEvaluate is None:
            continue

        # 分割法律组、法律和评价
        parts = lawEvaluate.split(':')
        if len(parts) != 3:
            continue

        law_group_name, law_name, evaluate = parts

        # 找到法律组和法律的键
        law_group_key = find_key_in_dict(law_group_name, dataDict.get("lawGroup", {}))
        law_key = None

        # 在对应的法律组中查找法律键
        if law_group_key and law_group_key in dataDict:
            law_key = find_key_in_dict(law_name, dataDict[law_group_key])

        if law_group_key and law_key:
            if law_group_key not in law_groups:
                law_groups[law_group_key] = []
            law_groups[law_group_key].append((law_key, evaluate))

    # 按照法律组组织内容
    for law_group_key, laws in law_groups.items():
        content += f"\n\t{law_group_key} = {{\n"
        for law_key, evaluate in laws:
            content += f"\t\t{law_key} = {evaluate}\n"
        content += "\t}"

    content += "\n}\n"

    # 确保目录存在
    ideologies_dir = ModFile + r'\common\ideologies'
    if not os.path.exists(ideologies_dir):
        os.makedirs(ideologies_dir, exist_ok=True)

    localization_dir = ModFile + r'\localization' + f'\\{language}'
    if not os.path.exists(localization_dir):
        os.makedirs(localization_dir, exist_ok=True)

    with open(os.path.join(ideologies_dir, f"{fileName}.txt"), 'a', encoding='utf-8-sig') as file:
        file.write(content)

    # 修改：确保yml文件以l_simp_chinese:开头
    localization_file_path = os.path.join(localization_dir, f"{localizationName}_l_{language}.yml")

    if os.path.exists(localization_file_path):
        with open(localization_file_path, 'r', encoding='utf-8-sig') as file:
            existing_content = file.read()

        # 如果文件内容不以l_simp_chinese:开头，则添加
        if not existing_content.strip().startswith('l_simp_chinese:'):
            existing_content = 'l_simp_chinese:' + '\n ' + existing_content

        # 添加新的本地化数据
        existing_content += ' ' + localisation

        # 写回文件
        with open(localization_file_path, 'w', encoding='utf-8-sig') as file:
            file.write(existing_content)
    else:
        # 文件不存在，创建新文件并添加l_simp_chinese:开头
        with open(localization_file_path, 'w', encoding='utf-8-sig') as file:
            file.write('l_simp_chinese:' + localisation)

    # 更新Mod.json
    # try:
    #    mod_json_path = 'json/Mod.json'
    #    if os.path.exists(mod_json_path):
    #        with open(mod_json_path, 'r', encoding='utf-8-sig') as file:
    #            mod_data = json.load(file)
    #
    #        # 在ideology那一行加入键值对
    #        if ideoList and ideoList[0]:
    #            mod_data["ideology"][ideoList[0]] = ideoList[2] if len(ideoList) > 2 else ""


#
#            # 写入更新后的数据到Mod.json文件
#            with open(mod_json_path, 'w', encoding='utf-8-sig') as file:
#                json.dump(mod_data, file, ensure_ascii=False, indent=4)
#    except Exception as e:
#        print(f"更新Mod.json失败: {str(e)}")


def loadChineseFile(GameFile, language):
    if GameFile is None:
        GameFile = ""
    if language is None:
        language = "simp_chinese"

    chineseFile = GameFile + r"\localization"
    combined_string = ""
    end_with = ""

    if language == 'simp_chinese':
        end_with = "simp_chinese.yml"
    elif language == 'english':
        end_with = "english.yml"

    if os.path.exists(chineseFile):
        for file_path in find_files(chineseFile, end_with):
            try:
                with open(file_path, "r", encoding="utf-8-sig") as file:
                    data = file.read()
                    data = re.sub(r':\d+', ':', data)
                    combined_string += data
            except Exception as e:
                print(f"读取文件 {file_path} 失败: {str(e)}")

    return combined_string


def loadModFile(modFile, dataDict, chineseDict):
    dataDict = loadModIdeology(modFile, dataDict, chineseDict)
    with open("json/Mod.json", "w", encoding='utf-8-sig') as file:
        json.dump(dataDict, file, indent=2)


def loadModIdeology(modFile, dataDict, chineseDict):
    search_result = ""
    ideologyFile = modFile + r"\common\ideologies"

    if os.path.exists(ideologyFile):
        for filename in glob.iglob(os.path.join(ideologyFile, '*.txt')):
            try:
                with open(filename, 'r', encoding='utf-8-sig') as file:
                    content = file.read().replace("\uFEFF", "")  # 替换 zwnbsp 字符
                    content = re.findall(r'^(\w+)\s*=', content, flags=re.MULTILINE)

                for ideology in content:
                    if ideology not in dataDict["ideology"]:
                        for line in chineseDict.split("\n"):
                            if ideology in line and "_desc" not in line:
                                search_result = line[line.find('"') + 1:line.rfind('"')]
                                dataDict["ideology"][ideology] = search_result
            except Exception as e:
                print(f"处理文件 {filename} 失败: {str(e)}")

    def create_icon_radiobutton(parent, text, value, variable, icon_path=None, tooltip=None):
        """创建带图标的单选按钮"""
        frame = ttk.Frame(parent)

        # 如果有图标路径且文件存在，加载图标
        if icon_path and os.path.exists(icon_path):
            try:
                image = Image.open(icon_path)
                image = image.resize((16, 16), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                # 保存引用防止垃圾回收
                if not hasattr(parent, '_icons'):
                    parent._icons = []
                parent._icons.append(photo)

                icon_label = ttk.Label(frame, image=photo)
                icon_label.pack(side='left', padx=(0, 2))
            except Exception as e:
                print(f"加载图标失败 {icon_path}: {e}")

        # 创建单选按钮
        radio = ttk.Radiobutton(frame, text=text, variable=variable, value=value)
        radio.pack(side='left')

        # 添加工具提示（如果有）
        if tooltip:
            add_tooltip(radio, tooltip)

        return frame

    def add_tooltip(widget, text):
        """添加工具提示"""

        def on_enter(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root + 10}+{event.y_root + 10}")
            label = ttk.Label(tooltip, text=text, background="lightyellow", relief='solid', borderwidth=1)
            label.pack()
            widget.tooltip = tooltip

        def on_leave(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()

        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    return dataDict