#!/usr/bin/env python3
"""
Blender 4.5 树生成器
使用批量操作和高效算法生成分形树
"""

import bpy
import math
import random
import time
from mathutils import Vector, Euler
from collections import deque


class TreeGenerator:
    """树生成器类"""

    def __init__(self):
        # 树的参数 - 带验证
        self.params = {
            'max_depth': 4,
            'base_length': 3.0,
            'length_factor': 0.75,
            'branch_angle': 25,
            'angle_variation': 10,
            'branches_per_node': (2, 3),  # 最小和最大分支数
        }

        # 验证参数
        self._validate_params()

        # 性能优化：缓存顶点位置
        self.vertex_positions = {}
        self.next_vertex_id = 0

    def _validate_params(self):
        """验证参数的合理性"""
        if not (1 <= self.params['max_depth'] <= 8):
            raise ValueError("max_depth 应该在 1-8 之间")
        if not (0.1 <= self.params['base_length'] <= 10.0):
            raise ValueError("base_length 应该在 0.1-10.0 之间")
        if not (0.1 <= self.params['length_factor'] <= 1.0):
            raise ValueError("length_factor 应该在 0.1-1.0 之间")
        if not (5 <= self.params['branch_angle'] <= 90):
            raise ValueError("branch_angle 应该在 5-90 度之间")

    def clear_scene(self):
        """安全地清除场景"""
        if bpy.context.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')

        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()

        # 清理孤立数据
        bpy.data.meshes.remove(bpy.data.meshes.get("TreeMesh")) if bpy.data.meshes.get("TreeMesh") else None

    def create_base_mesh(self):
        """创建基础网格"""
        start_pos = Vector((0, 0, 0))
        end_pos = Vector((0, 0, self.params['base_length']))

        # 创建网格数据
        mesh_data = bpy.data.meshes.new(name="TreeMesh")

        # 初始顶点和边
        vertices = [start_pos, end_pos]
        edges = [(0, 1)]

        mesh_data.from_pydata(vertices, edges, [])
        mesh_data.update()

        # 创建对象
        tree_obj = bpy.data.objects.new("TreeLine", mesh_data)
        bpy.context.collection.objects.link(tree_obj)

        # 激活对象
        bpy.context.view_layer.objects.active = tree_obj
        bpy.ops.object.select_all(action='DESELECT')
        tree_obj.select_set(True)

        return tree_obj, mesh_data

    def apply_modifiers(self, tree_obj):
        """应用修改器"""
        try:
            # 添加蒙皮修改器
            bpy.ops.object.modifier_add(type='SKIN')
            skin_mod = tree_obj.modifiers.get("Skin")

            # 添加细分修改器
            bpy.ops.object.modifier_add(type='SUBSURF')
            subdiv_mod = tree_obj.modifiers.get("Subdivision")

        except Exception as e:
            print(f"修改器应用失败: {e}")

    def create_material(self):
        """创建树材质"""
        mat_name = "TreeMaterial"
        if mat_name in bpy.data.materials:
            return bpy.data.materials[mat_name]

        mat = bpy.data.materials.new(name=mat_name)
        mat.use_nodes = True

        nodes = mat.node_tree.nodes
        links = mat.node_tree.links

        # 清除默认节点
        nodes.clear()

        # 创建材质节点
        output = nodes.new(type='ShaderNodeOutputMaterial')
        principled = nodes.new(type='ShaderNodeBsdfPrincipled')

        # 棕色树皮材质
        principled.inputs['Base Color'].default_value = (0.4, 0.2, 0.1, 1.0)
        principled.inputs['Roughness'].default_value = 0.8
        principled.inputs['Metallic'].default_value = 0.1

        links.new(principled.outputs['BSDF'], output.inputs['Surface'])

        return mat

    def calculate_branch_direction(self, parent_direction, angle_variation=0):
        """计算分支方向"""
        base_angle = math.radians(self.params['branch_angle'])
        variation = math.radians(self.params['angle_variation'] + angle_variation)

        # 随机分支角度
        branch_angle = base_angle + random.uniform(-variation, variation)

        # 随机方位角
        azimuth = random.uniform(0, 2 * math.pi)

        # 计算旋转矩阵
        if abs(parent_direction.z) < 0.999:
            up = Vector((0, 0, 1))
            right = parent_direction.cross(up).normalized()
            forward = right.cross(parent_direction).normalized()
        else:
            right = Vector((1, 0, 0))
            forward = Vector((0, 1, 0))

        # 组合旋转
        cos_az = math.cos(azimuth)
        sin_az = math.sin(azimuth)
        cos_br = math.cos(branch_angle)
        sin_br = math.sin(branch_angle)

        new_direction = (
            parent_direction * cos_br +
            right * (sin_az * sin_br) +
            forward * (cos_az * sin_br)
        ).normalized()

        return new_direction

    def generate_tree_data(self):
        """生成树的拓扑数据（不创建几何体）"""
        branches = []

        # 根部分支
        root_start = Vector((0, 0, 0))
        root_end = Vector((0, 0, self.params['base_length']))

        branches.append({
            'start': root_start,
            'end': root_end,
            'depth': 0
        })

        # 使用队列进行广度优先生成
        queue = deque([(root_end, Vector((0, 0, 1)), self.params['base_length'], 1)])

        while queue:
            start_pos, direction, length, depth = queue.popleft()

            if depth >= self.params['max_depth'] or length < 0.1:
                continue

            # 生成当前深度的分支
            num_branches = random.randint(*self.params['branches_per_node'])

            for i in range(num_branches):
                # 计算分支方向
                branch_direction = self.calculate_branch_direction(direction, i * 5)

                # 计算分支长度和半径
                branch_length = length * self.params['length_factor'] * random.uniform(0.8, 1.2)
                end_pos = start_pos + branch_direction * branch_length

                # 添加到分支列表
                branches.append({
                    'start': start_pos,
                    'end': end_pos,
                    'depth': depth
                })

                # 添加到队列继续生成
                queue.append((end_pos, branch_direction, branch_length, depth + 1))

        return branches

    def create_tree_mesh(self, branches):
        """批量创建树网格"""
        # 收集所有顶点
        vertices = []
        edges = []
        vertex_map = {}
        vertex_index = 0

        # 处理根部分支
        for branch in branches:
            start_pos = branch['start']
            end_pos = branch['end']

            # 将Vector转换为元组作为字典键
            start_key = (round(start_pos.x, 6), round(start_pos.y, 6), round(start_pos.z, 6))
            end_key = (round(end_pos.x, 6), round(end_pos.y, 6), round(end_pos.z, 6))

            # 检查起点是否已存在
            if start_key not in vertex_map:
                vertex_map[start_key] = vertex_index
                vertices.append(start_pos)
                vertex_index += 1

            # 检查终点是否已存在
            if end_key not in vertex_map:
                vertex_map[end_key] = vertex_index
                vertices.append(end_pos)
                vertex_index += 1

            # 添加边
            start_idx = vertex_map[start_key]
            end_idx = vertex_map[end_key]
            edges.append([start_idx, end_idx])

        # 创建网格
        mesh_data = bpy.data.meshes.new(name="TreeMesh")
        mesh_data.from_pydata(vertices, edges, [])
        mesh_data.update()

        return mesh_data

    def finalize_tree(self, tree_obj, branches):
        """完成树的最终设置"""
        # 应用材质
        mat = self.create_material()
        if tree_obj.data.materials:
            tree_obj.data.materials[0] = mat
        else:
            tree_obj.data.materials.append(mat)

        # 设置显示模式
        tree_obj.display_type = 'SOLID'

        # 选中对象
        bpy.ops.object.select_all(action='DESELECT')
        tree_obj.select_set(True)
        bpy.context.view_layer.objects.active = tree_obj

    def generate_tree(self):
        """主生成函数"""
        start_time = time.time()

        try:
            # 清除场景
            self.clear_scene()

            # 生成树拓扑数据
            print("生成树拓扑数据...")
            branches = self.generate_tree_data()

            # 批量创建网格
            print("创建网格几何体...")
            mesh_data = self.create_tree_mesh(branches)

            # 创建对象
            tree_obj = bpy.data.objects.new("TreeLine", mesh_data)
            bpy.context.collection.objects.link(tree_obj)
            bpy.context.view_layer.objects.active = tree_obj

            # 应用修改器
            print("应用修改器...")
            self.apply_modifiers(tree_obj)

            # 完成设置
            print("完成最终设置...")
            self.finalize_tree(tree_obj, branches)

            # 输出统计信息
            end_time = time.time()
            print(f"\n树生成完成！")
            print(f"生成时间: {end_time - start_time:.2f} 秒")
            print(f"总分支数: {len(branches)}")
            print(f"总顶点数: {len(mesh_data.vertices)}")
            print(f"总边数: {len(mesh_data.edges)}")
            print(f"最大深度: {self.params['max_depth']}")

            return tree_obj

        except Exception as e:
            print(f"生成过程中出现错误: {e}")
            return None


def main():
    """主函数"""
    # 创建生成器
    generator = TreeGenerator()

    # 可以自定义参数
    generator.params.update({
        'max_depth': 4,
        'base_length': 3.0,
        'length_factor': 0.75,
        'branch_angle': 30,
        'angle_variation': 15,
        'branches_per_node': (2, 3),
    })

    # 生成树
    tree = generator.generate_tree()

    if tree:
        print("树生成成功！")


if __name__ == "__main__":
    main()